const fs = require('fs');
const path = require('path');
const vscode = require('vscode');
const { findBlock, isUzupySource } = require('./blocks');
const { findProject, findUv, projectScript, runUv, setupCommands, usesUzupy } = require('./environment');
const { Session } = require('./session');
const { describe, ownNames, suggest } = require('./suggestions');

const UV_GUIDE = 'https://docs.astral.sh/uv/getting-started/installation/';

let session = null;
let starting = null;
let output, status, problems, running, failed, message;

function activate(context) {
  output = vscode.window.createOutputChannel('uzupy');
  problems = vscode.languages.createDiagnosticCollection('uzupy');
  status = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left);
  status.command = 'uzupy.hush';
  status.tooltip = 'Click to stop all sound (hush)';
  const highlight = (color) =>
    vscode.window.createTextEditorDecorationType({ isWholeLine: true, backgroundColor: new vscode.ThemeColor(color) });
  running = highlight('editor.wordHighlightStrongBackground');
  failed = highlight('inputValidation.errorBackground');
  message = vscode.window.createTextEditorDecorationType({
    after: { margin: '0 0 0 2em', color: new vscode.ThemeColor('errorForeground') },
  });
  const command = (name, f) => vscode.commands.registerCommand(name, f);
  context.subscriptions.push(
    output, problems, status, running, failed, message,
    command('uzupy.evalBlock', evalBlock),
    command('uzupy.hush', hush),
    command('uzupy.restart', restart),
    vscode.languages.registerCompletionItemProvider({ language: 'python' }, { provideCompletionItems }, '.'),
    vscode.window.onDidChangeActiveTextEditor(updateContext),
    vscode.workspace.onDidChangeTextDocument((e) => {
      if (e.contentChanges.length && problems.has(e.document.uri)) clearError(e.document);
      if (e.document === vscode.window.activeTextEditor?.document) updateContext();
    }),
    { dispose: () => session?.stop() },
  );
  updateContext();
}

function updateContext() {
  const document = vscode.window.activeTextEditor?.document;
  const active = document?.languageId === 'python' && isUzupySource(document.getText());
  vscode.commands.executeCommand('setContext', 'uzupy.isUzupyFile', Boolean(active));
}

// ── Suggestions ──────────────────────────────────

function provideCompletionItems(document, position) {
  const all = document.getText();
  if (!isUzupySource(all) || !vscode.workspace.getConfiguration('uzupy').get('suggestions')) return;
  const found = suggest(all.slice(0, document.offsetAt(position)));
  if (!found.length) return;
  const { Function, Method, Variable } = vscode.CompletionItemKind;
  const items = found.map((entry) => {
    const kind = entry.place !== 'function' ? Method : entry.snippet.endsWith(')') ? Function : Variable;
    const item = new vscode.CompletionItem(entry.name, kind);
    item.detail = entry.signature;
    item.documentation = new vscode.MarkdownString(describe(entry));
    item.insertText = new vscode.SnippetString(entry.snippet);
    item.sortText = entry.order;
    return item;
  });
  // VS Code leaves out the words of the file as soon as there are other suggestions. Without a Python extension,
  // which knows the names in the file, they would be missing.
  if (found[0].place === 'function' && !vscode.extensions.getExtension('ms-python.python')) {
    for (const name of ownNames(all)) {
      const item = new vscode.CompletionItem(name, Variable);
      item.sortText = `0${name}`;
      items.push(item);
    }
  }
  return items;
}

// ── Running blocks ───────────────────────────────

async function evalBlock() {
  const editor = vscode.window.activeTextEditor;
  if (!editor) return;
  const { document, selection } = editor;
  const lines = document.getText().split(/\r?\n/);
  // A selection that ends at the start of a line does not include that line.
  const last = !selection.isEmpty && selection.end.character === 0 ? selection.end.line - 1 : selection.end.line;
  const block = findBlock(lines, selection.start.line, last);
  if (!block) {
    vscode.window.setStatusBarMessage('uzupy: No code at the cursor', 2000);
    return;
  }
  flash(editor, running, block);
  let result;
  try {
    const current = await start(document);
    result = await current?.run({ code: block.code, line: block.start + 1, file: document.fileName });
  } catch (e) {
    showStartError(e);
    return { ok: false, error: e.message };
  }
  if (!result) return;
  if (result.ok) clearError(document);
  else showError(editor, block, result);
  return result;
}

function flash(editor, type, { start, end }) {
  editor.setDecorations(type, [new vscode.Range(start, 0, end, 0)]);
  setTimeout(() => editor.setDecorations(type, []), 200);
}

function showError(editor, block, { line, error }) {
  const { document } = editor;
  const row = Math.min(Math.max((line ?? block.start + 1) - 1, 0), document.lineCount - 1);
  const range = document.lineAt(row).range;
  problems.set(document.uri, [new vscode.Diagnostic(range, error, vscode.DiagnosticSeverity.Error)]);
  editor.setDecorations(message, [{ range, renderOptions: { after: { contentText: '← ' + error.split('\n')[0] } } }]);
  flash(editor, failed, block);
  output.appendLine(`${path.basename(document.fileName)}:${row + 1}: ${error}`);
}

function clearError(document) {
  problems.delete(document.uri);
  for (const editor of vscode.window.visibleTextEditors) {
    if (editor.document === document) editor.setDecorations(message, []);
  }
}

async function hush() {
  if (!session) return;
  const reply = session.run({ code: 'hush()' }).catch(() => {});
  const timeout = new Promise((resolve) => setTimeout(resolve, 2000, 'timeout'));
  if ((await Promise.race([reply, timeout])) !== 'timeout') return;
  const answer = await vscode.window.showWarningMessage(
    'uzupy is not responding. It may be running code that never ends.', 'Restart');
  if (answer) restart();
}

// ── The process ──────────────────────────────────

/** Returns the running session, or sets one up. Resolves to null if the setup was cancelled. */
function start(document) {
  if (session) return session.ready.then(() => session);
  // Running another block during the setup must not start a second process.
  starting ??= launch(document).finally(() => (starting = null));
  return starting;
}

async function launch(document) {
  const folder = vscode.workspace.getWorkspaceFolder(document.uri)?.uri.fsPath;
  const directory = document.isUntitled ? folder ?? vscode.workspace.workspaceFolders?.[0]?.uri.fsPath : path.dirname(document.fileName);
  const command = await prepare(directory, folder);
  if (!command) return null;
  output.appendLine(`Starting ${command}`);
  const created = new Session(command, directory, {
    onLog: (text) => output.appendLine(text),
    onExit: (ended) => {
      if (session !== ended) return;
      session = null;
      status.hide();
    },
  });
  session = created;
  await created.ready;
  status.text = '$(unmute) uzupy';
  status.show();
  return created;
}

/**
 * Returns the uzupy executable of the project the file is in. If the file is not in one, offers to set up
 * the folder open in VS Code, or the folder of the file. Resolves to null if the user declines.
 */
async function prepare(directory, open) {
  if (!directory) throw new Error('save the file in a folder first. uzupy is set up in that folder');
  let project = findProject(directory);
  if (!project || !usesUzupy(project)) {
    requireUv();
    const setUp = project ? 'Add uzupy' : 'Set Up';
    const question = project
      ? `The project in ${project} does not include uzupy yet. Add it with uv?`
      : `Set up ${open ?? directory} for uzupy with uv? This adds pyproject.toml, uv.lock and .venv to the folder.`;
    if ((await vscode.window.showInformationMessage(question, setUp)) !== setUp) return null;
    project ??= open ?? directory;
    for (const args of setupCommands(project)) await uv('Setting up the folder', args);
  }
  const script = projectScript(project);
  if (!fs.existsSync(script)) await uv('Setting up the environment', ['sync', '--inexact', '--project', project]);
  return script;
}

function requireUv() {
  const found = findUv(vscode.workspace.getConfiguration('uzupy').get('uvPath'));
  if (!found) throw Object.assign(new Error('uv was not found'), { missingUv: true });
  return found;
}

function uv(title, args) {
  const command = requireUv();
  output.appendLine(`${command} ${args.join(' ')}`);
  return vscode.window.withProgress(
    { location: vscode.ProgressLocation.Notification, title: `uzupy: ${title} (first time only)` },
    () => runUv(command, args, (line) => output.appendLine(line)),
  );
}

async function showStartError(error) {
  if (error.missingUv) {
    const guide = 'How to Install uv';
    const answer = await vscode.window.showErrorMessage(
      'uzupy needs uv. Once uv is installed, the rest is set up automatically, including Python.', guide);
    if (answer === guide) vscode.env.openExternal(vscode.Uri.parse(UV_GUIDE));
    return;
  }
  const log = 'Show Log';
  const answer = await vscode.window.showErrorMessage(`Could not start uzupy: ${error.message}`, log);
  if (answer === log) output.show();
}

function restart() {
  const old = session;
  session = null;
  old?.stop();
  status.hide();
  vscode.window.setStatusBarMessage('uzupy: Stopped. Running a block starts it again.', 3000);
}

module.exports = { activate };

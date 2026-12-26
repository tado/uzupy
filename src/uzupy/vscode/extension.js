const fs = require('fs');
const path = require('path');
const vscode = require('vscode');
const { findBlock, isUzupySource } = require('./blocks');
const { SOURCE, findProject, findTool, findUv, projectScript, runUv } = require('./environment');
const { Session } = require('./session');

const UV_GUIDE = 'https://docs.astral.sh/uv/getting-started/installation/';

let session = null;
let starting = null;
let output, status, problems, running, failed, message;

function activate(context) {
  output = vscode.window.createOutputChannel('uzupy');
  problems = vscode.languages.createDiagnosticCollection('uzupy');
  status = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left);
  status.command = 'uzupy.hush';
  status.tooltip = 'クリックですべて止める (hush)';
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

// ── 実行 ─────────────────────────────────────────

async function evalBlock() {
  const editor = vscode.window.activeTextEditor;
  if (!editor) return;
  const { document, selection } = editor;
  const lines = document.getText().split(/\r?\n/);
  // 行頭まで選択したときは、その行を含めない。
  const last = !selection.isEmpty && selection.end.character === 0 ? selection.end.line - 1 : selection.end.line;
  const block = findBlock(lines, selection.start.line, last);
  if (!block) {
    vscode.window.setStatusBarMessage('uzupy: カーソルの位置にコードがありません', 2000);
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
    'uzupy が応答しません。終わらない処理を実行しているかもしれません。', '再起動');
  if (answer) restart();
}

// ── プロセス ──────────────────────────────────────

/** 動いていれば今のものを、無ければ用意して返す。用意をやめたときは null。 */
function start(document) {
  if (session) return session.ready.then(() => session);
  // 用意の途中でもう一度実行されても、二重に起動しない。
  starting ??= launch(document).finally(() => (starting = null));
  return starting;
}

async function launch(document) {
  const folder = vscode.workspace.getWorkspaceFolder(document.uri)?.uri.fsPath;
  const directory = document.isUntitled ? folder ?? vscode.workspace.workspaceFolders?.[0]?.uri.fsPath : path.dirname(document.fileName);
  const command = await prepare(directory);
  if (!command) return null;
  output.appendLine(`起動: ${command}`);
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

/** uzupy の実行ファイルを返す。無ければ uv で用意する（必要なら Python も uv が入れる）。 */
async function prepare(directory) {
  const project = directory && findProject(directory);
  if (project) {
    const script = projectScript(project);
    if (!fs.existsSync(script)) await uv('環境を準備しています', ['sync', '--inexact', '--project', project]);
    return script;
  }
  const installed = await findTool(requireUv());
  if (installed) return installed;
  const install = 'インストール';
  const answer = await vscode.window.showInformationMessage(
    'uzupy の本体がまだ入っていません。uv でインストールしますか？ 必要な Python も uv が用意します。', install);
  if (answer !== install) return null;
  await uv('インストールしています', ['tool', 'install', SOURCE]);
  return findTool(requireUv());
}

function requireUv() {
  const found = findUv(vscode.workspace.getConfiguration('uzupy').get('uvPath'));
  if (!found) throw Object.assign(new Error('uv が見つかりません'), { missingUv: true });
  return found;
}

function uv(title, args) {
  const command = requireUv();
  output.appendLine(`${command} ${args.join(' ')}`);
  return vscode.window.withProgress(
    { location: vscode.ProgressLocation.Notification, title: `uzupy: ${title}（初回だけ）` },
    () => runUv(command, args, (line) => output.appendLine(line)),
  );
}

async function showStartError(error) {
  if (error.missingUv) {
    const guide = 'uv の入れ方を見る';
    const answer = await vscode.window.showErrorMessage(
      'uzupy には uv が必要です。uv を入れると、Python を含む残りの準備は自動で行います。', guide);
    if (answer === guide) vscode.env.openExternal(vscode.Uri.parse(UV_GUIDE));
    return;
  }
  const log = 'ログを見る';
  const answer = await vscode.window.showErrorMessage(`uzupy を起動できません: ${error.message}`, log);
  if (answer === log) output.show();
}

function restart() {
  const old = session;
  session = null;
  old?.stop();
  status.hide();
  vscode.window.setStatusBarMessage('uzupy: 止めました。次にブロックを実行すると起動します', 3000);
}

module.exports = { activate };

const assert = require('node:assert');
const fs = require('node:fs');
const Module = require('node:module');
const os = require('node:os');
const path = require('node:path');
const { test } = require('node:test');

const ROOT = path.join(__dirname, '..', '..');
const source = (name) => require(path.join(ROOT, 'src/uzupy/vscode', name));
const environment = source('environment');
const { FIRST_PATTERNS, NAME, checkName, createProject } = source('project');
const { findUv, projectScript, runUv, usesUzupy } = environment;

function temporary(t) {
  const top = fs.mkdtempSync(path.join(os.tmpdir(), 'uzupy-'));
  t.after(() => fs.rmSync(top, { recursive: true, maxRetries: 5 }));
  return top;
}

test('checks the name of a project', (t) => {
  const top = temporary(t);
  for (const good of [NAME, 'Grüße ♪', ' two words ', 'v1.2']) assert.strictEqual(checkName(good, top), undefined);
  for (const bad of ['', '  ', 'a/b', 'a\\b', '..', '.hidden', 'end.', 'what?']) assert.ok(checkName(bad), bad);
  fs.mkdirSync(path.join(top, NAME));
  assert.strictEqual(checkName(NAME), undefined);
  assert.match(checkName(` ${NAME} `, top), /already/);
});

test('the READMEs show the first song', () => {
  for (const name of ['README.md', 'src/uzupy/vscode/README.md']) {
    const text = fs.readFileSync(path.join(ROOT, name), 'utf8').replace(/\r/g, '').replace(/^ {3}/gm, '');
    assert.ok(text.includes(FIRST_PATTERNS), name);
  }
});

test('creates a project, and leaves a project around it alone', { skip: !findUv('') }, async (t) => {
  const top = temporary(t);
  const around = '[project]\nname = "around"\nversion = "0.1.0"\nrequires-python = ">=3.12"\ndependencies = []\n';
  fs.writeFileSync(path.join(top, 'pyproject.toml'), around);
  const lines = [];
  const run = (args) => runUv(findUv(''), args, (x) => lines.push(x));
  const song = await createProject(top, ' Grüße ♪ ', run, ROOT).catch((e) => {
    assert.fail(`${e.message}\n${lines.join('\n')}`);
  });
  const folder = path.join(top, 'Grüße ♪');
  assert.strictEqual(song, path.join(folder, 'song.py'));
  assert.strictEqual(fs.readFileSync(song, 'utf8'), FIRST_PATTERNS);
  assert.deepStrictEqual(fs.readdirSync(folder).sort(), ['.venv', 'pyproject.toml', 'song.py', 'uv.lock']);
  assert.ok(usesUzupy(folder));
  assert.ok(fs.existsSync(projectScript(folder)));
  assert.strictEqual(fs.readFileSync(path.join(top, 'pyproject.toml'), 'utf8'), around);
  assert.deepStrictEqual(fs.readdirSync(top).sort(), ['Grüße ♪', 'pyproject.toml']);
});

test('never touches a folder that exists', async (t) => {
  const top = temporary(t);
  fs.mkdirSync(path.join(top, NAME));
  fs.writeFileSync(path.join(top, NAME, 'song.py'), 'mine');
  await assert.rejects(createProject(top, NAME, () => assert.fail('uv ran')), /EEXIST/);
  assert.strictEqual(fs.readFileSync(path.join(top, NAME, 'song.py'), 'utf8'), 'mine');
});

test('leaves nothing behind when uv fails or is stopped', async (t) => {
  const top = temporary(t);
  const node = (code, signal) => runUv(process.execPath, ['-e', code], () => {}, signal);
  const fail = () => {
    fs.writeFileSync(path.join(top, NAME, 'pyproject.toml'), '');
    return node('console.error("error: no network"); process.exit(1)');
  };
  await assert.rejects(createProject(top, NAME, fail), { message: 'no network' });
  assert.deepStrictEqual(fs.readdirSync(top), []);

  const cancel = new AbortController();
  let runs = 0;
  const wait = () => {
    runs++;
    setTimeout(() => cancel.abort(), 100);
    return node('setTimeout(() => {}, 60000)', cancel.signal);
  };
  await assert.rejects(createProject(top, NAME, wait));
  await assert.rejects(node('', cancel.signal), { name: 'AbortError' });
  assert.strictEqual(runs, 1);
  assert.deepStrictEqual(fs.readdirSync(top), []);
});

/** Loads extension.js with a stand-in for VS Code. answers holds what the user does at each question. */
function load(t, answers, { open, uv = async () => {} } = {}) {
  const asked = [];
  const commands = {};
  const noop = () => ({ dispose() {} });
  const next = (kind) => async (options, ...buttons) => {
    asked.push([kind, options.title ?? options, options.prompt ?? options.defaultUri?.fsPath]);
    const answer = answers.shift();
    return typeof answer === 'number' ? buttons[answer] : answer;
  };
  const file = (fsPath) => ({ fsPath });
  const vscode = {
    window: {
      showInputBox: next('name'), showOpenDialog: next('folder'), showInformationMessage: next('message'),
      showErrorMessage: next('error'), showTextDocument: async (uri) => asked.push(['shows', uri.fsPath]),
      createOutputChannel: () => ({ appendLine() {} }), createStatusBarItem: () => ({}),
      createTextEditorDecorationType: noop, onDidChangeActiveTextEditor: noop,
      withProgress: (_, run) => run({ report() {} }, { onCancellationRequested() {} }),
    },
    workspace: {
      workspaceFolders: open && [{ uri: file(open) }], onDidChangeTextDocument: noop,
      getWorkspaceFolder: (uri) => (open && uri.fsPath.startsWith(open + path.sep) ? {} : undefined),
      getConfiguration: () => ({ get: () => '' }),
    },
    commands: {
      registerCommand: (name, f) => (commands[name] = f),
      executeCommand: async (name, uri, options) => {
        if (name !== 'vscode.openFolder') return;
        asked.push(['opens', uri.fsPath, options.forceNewWindow, options.filesToOpen.map((x) => x.fsPath)]);
      },
    },
    languages: { createDiagnosticCollection: noop, registerCompletionItemProvider: noop },
    Uri: { file }, ThemeColor: class {}, StatusBarAlignment: {}, ProgressLocation: {},
  };
  const original = Module._load;
  Module._load = (name, ...rest) => (name === 'vscode' ? vscode : original(name, ...rest));
  t.mock.method(environment, 'runUv', uv);
  t.mock.method(environment, 'findUv', () => 'uv');
  const extension = path.join(ROOT, 'src/uzupy/vscode/extension.js');
  delete require.cache[extension];
  try {
    require(extension).activate({ subscriptions: [] });
  } finally {
    Module._load = original;
  }
  return { asked, create: commands['uzupy.createProject'] };
}

test('asks for a name and a folder, and opens the project with its song', async (t) => {
  const top = temporary(t);
  const { asked, create } = load(t, ['tunes', [{ fsPath: top }], 1]);
  await create();
  const folder = path.join(top, 'tunes');
  assert.deepStrictEqual(asked, [
    ['name', 'New uzupy Project (1/2)', 'Enter project name'],
    ['folder', 'New uzupy Project (2/2)', undefined],
    ['message', `uzupy: Created ${folder}. The extension runs there once you trust the folder.`, undefined],
    ['opens', folder, true, [path.join(folder, 'song.py')]],
  ]);
});

test('starts next to the open project, and asks again if the name is taken', async (t) => {
  const top = temporary(t);
  const open = path.join(top, NAME);
  fs.mkdirSync(open);
  fs.writeFileSync(path.join(open, 'pyproject.toml'), '');
  const { asked, create } = load(t, [NAME, [{ fsPath: top }], 'new', 0], { open });
  await create();
  assert.deepStrictEqual(asked[1], ['folder', 'New uzupy Project (2/2)', top]);
  assert.match(asked[2][2], /already/);
  assert.deepStrictEqual(asked[4].slice(0, 3), ['opens', path.join(top, 'new'), false]);
  assert.deepStrictEqual(fs.readdirSync(open), ['pyproject.toml']);
});

test('opens the song at once if the project is inside the open folder', async (t) => {
  const open = temporary(t);
  const { asked, create } = load(t, [NAME, [{ fsPath: open }]], { open });
  await create();
  assert.deepStrictEqual(asked[1][2], open);
  assert.deepStrictEqual(asked[2], ['shows', path.join(open, NAME, 'song.py')]);
});

test('creates nothing if the user stops at a question, and gives the reason if uv fails', async (t) => {
  const top = temporary(t);
  for (const answers of [[undefined], [NAME, undefined]]) await load(t, answers).create();
  const { asked, create } = load(t, [NAME, [{ fsPath: top }]], { uv: async () => { throw new Error('no network'); } });
  await create();
  assert.deepStrictEqual(asked[2].slice(0, 2), ['error', 'Could not create the project: no network']);
  assert.deepStrictEqual(fs.readdirSync(top), []);
});

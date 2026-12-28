const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { test } = require('node:test');

const ROOT = path.join(__dirname, '..', '..');
const source = (name) => require(path.join(ROOT, 'src/uzupy/vscode', name));
const { findBlock, isUzupySource } = source('blocks');
const { SOURCE, findProject, findUv, projectScript, runUv, setupCommands, usesUzupy } = source('environment');
const { Session } = source('session');
const { describe, ownNames, placeAt, suggest } = source('suggestions');

const SONG = `from uzupy import *

d1 << s("bd*4")

d2 << (
    s("hh*8")
    # .gain(0.5)
    .pan("0 1")
)`.split('\n');

test('picks the block between blank lines', () => {
  assert.deepStrictEqual(findBlock(SONG, 2), { start: 2, end: 2, code: 'd1 << s("bd*4")' });
  for (const line of [4, 6, 8]) {
    const block = findBlock(SONG, line);
    assert.deepStrictEqual([block.start, block.end], [4, 8]);
  }
  assert.strictEqual(findBlock(SONG, 0).code, 'from uzupy import *');
  assert.strictEqual(findBlock(SONG, 1), null);
});

test('uses a selection as it is, across blank lines', () => {
  const block = findBlock(SONG, 1, 5);
  assert.deepStrictEqual([block.start, block.end], [2, 5]);
  assert.strictEqual(findBlock(['', ' ', ''], 0, 2), null);
});

test('only applies to files that use uzupy', () => {
  assert.ok(isUzupySource('import os\nfrom uzupy import *'));
  assert.ok(isUzupySource('import uzupy'));
  assert.ok(!isUzupySource('# from uzupy import *'));
  assert.ok(!isUzupySource('import uzupy2'));
});

test('gives the reason when the process cannot start', async () => {
  const ended = [];
  const session = new Session('/no/such/python', undefined, { onLog() {}, onExit: (s) => ended.push(s) });
  await assert.rejects(session.run({ code: '1' }), /ENOENT/);
  assert.deepStrictEqual(ended, [session]);
});

test('looks upwards for the nearest project and whether it uses uzupy', (t) => {
  const top = fs.mkdtempSync(path.join(os.tmpdir(), 'uzupy-'));
  t.after(() => fs.rmSync(top, { recursive: true }));
  const make = (dir, text) => {
    fs.mkdirSync(path.join(top, dir), { recursive: true });
    if (text) fs.writeFileSync(path.join(top, dir, 'pyproject.toml'), text);
    return path.join(top, dir);
  };
  const songs = make('songs', '[project]\nname = "songs"\ndependencies = ["uzupy"]');
  assert.strictEqual(findProject(make('songs/live/2026')), songs);
  assert.ok(usesUzupy(songs));
  const other = make('songs/other', '[project]\nname = "x"\ndependencies = ["uzupy-tools"]');
  assert.strictEqual(findProject(other), other);
  assert.ok(!usesUzupy(other));
  assert.strictEqual(findProject(path.join(ROOT, 'examples')), ROOT);
  assert.ok(usesUzupy(ROOT));
  assert.strictEqual(findProject(make('plain')), null);
});

test('finds uv on the PATH or in the usual places', (t) => {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'uzupy-'));
  t.after(() => fs.rmSync(home, { recursive: true }));
  const uv = path.join(home, '.local', 'bin', process.platform === 'win32' ? 'uv.exe' : 'uv');
  fs.mkdirSync(path.dirname(uv), { recursive: true });
  fs.writeFileSync(uv, '');
  assert.strictEqual(findUv('', { PATH: '/nowhere' }, home), uv);
  assert.strictEqual(findUv('', { PATH: path.dirname(uv) }, '/nowhere'), uv);
  assert.strictEqual(findUv('/my/uv', { PATH: '' }, home), '/my/uv');
});

test('sets up a folder without touching anything outside it', { skip: !findUv('') }, async (t) => {
  const top = fs.mkdtempSync(path.join(os.tmpdir(), 'uzupy-'));
  t.after(() => fs.rmSync(top, { recursive: true, maxRetries: 5 }));
  const folder = path.join(top, 'Grüße ♪');
  fs.mkdirSync(folder);
  fs.writeFileSync(path.join(folder, 'song.py'), 'from uzupy import *\n');
  const lines = [];
  for (const args of setupCommands(folder, ROOT)) {
    assert.ok(!args.includes('tool'));
    await runUv(findUv(''), args, (x) => lines.push(x)).catch((e) => assert.fail(`${e.message}\n${lines.join('\n')}`));
  }
  assert.ok(usesUzupy(findProject(folder)));
  assert.ok(fs.existsSync(projectScript(folder)));
  assert.deepStrictEqual(fs.readdirSync(folder).sort(), ['.venv', 'pyproject.toml', 'song.py', 'uv.lock']);
  assert.deepStrictEqual(fs.readdirSync(top), ['Grüße ♪']);
  assert.deepStrictEqual(setupCommands(folder), [['add', '--project', folder, SOURCE]]);
});

test('gives the reason when uv fails', async () => {
  const lines = [];
  await assert.rejects(runUv(process.execPath, ['-e', 'console.error("Grüße ♪"); process.exit(2)'], (x) => lines.push(x)), /Grüße ♪/);
  assert.deepStrictEqual(lines, ['Grüße ♪']);
  for (const [printed, reason] of [
    ['error: failed\n  cause: no solution\n  cause: too old\n         and so on\n\nhint: try --frozen', 'too old'],
    ['warning: careful\nerror: failed', 'failed'],
  ]) {
    const uv = `console.error(${JSON.stringify(printed)}); process.exit(1)`;
    await assert.rejects(runUv(process.execPath, ['-e', uv], () => {}), { message: reason });
  }
  assert.strictEqual(SOURCE, 'git+https://github.com/tado/uzupy');
});

test('talks to the real uzupy', { skip: !fs.existsSync(projectScript(ROOT)) }, async () => {
  const logs = [];
  const session = new Session(projectScript(ROOT), ROOT, { onLog: (x) => logs.push(x), onExit() {} });
  const [good, bad] = await Promise.all([
    session.run({ code: "print('Grüße ♪')", line: 1, file: 'a.py' }),
    session.run({ code: 'd1 << (', line: 5, file: 'a.py' }),
  ]);
  assert.strictEqual(good.ok, true);
  assert.deepStrictEqual([bad.ok, bad.line], [false, 5]);
  assert.ok(logs.includes('Grüße ♪'));
  const stuck = session.run({ code: 'while True: pass' });
  session.stop();
  assert.strictEqual((await stuck).ok, false);
});

test('knows what can be written at the cursor', () => {
  const at = (text) => placeAt(`from uzupy import *\nimport numpy as np, random\n\n${text}`);
  for (const text of ['s("bd").', 'd1 << s("bd").ju', 'd1 << (\n    s("bd")\n    .', 'lambda p: p.', 'sine.sl']) {
    assert.strictEqual(at(text), 'method', text);
  }
  for (const text of ['d1.', 'd16.so', 'p("my drums").']) assert.strictEqual(at(text), 'slot', text);
  for (const text of ['', 'sta', 'd1 << s("bd").jux(re', 's("c\'maj") + no', '"""a "quote" """\nst', 's("bd\nst']) {
    assert.strictEqual(at(text), 'function', text);
  }
  for (const text of [
    's("bd', 's("0 .', "s('it\\'s", '# ju', 's("#") # .', '"""a\nju', // in strings and comments
    'gain(0.', 'gain(.', '3e', '"a".', 'x[0].', // numbers, and values that are no patterns
    'np.', 'random.cho', 'from uzupy import st', 'def st', 'for st', 'lambda st',
  ]) {
    assert.strictEqual(at(text), null, text);
  }
});

test('suggests functions, methods and controls where they fit', () => {
  const names = (text) => suggest(text).map((entry) => entry.name);
  const find = (text, name) => suggest(text).find((entry) => entry.name === name);
  assert.deepStrictEqual(names('d1.').sort(), ['mute', 'silence', 'solo', 'unmute', 'unsolo']);
  assert.deepStrictEqual(names('gain(0.'), []);
  assert.strictEqual(find('s("bd").', 'jux_by').snippet, 'jux_by(${1:amount}, ${2:f})');
  assert.strictEqual(find('s("bd").', 'room').snippet, 'room(${1:value})');
  assert.strictEqual(find('s("bd").', 'stack'), undefined);
  assert.strictEqual(find('d1 << ', 's').snippet, 's("${1:value}")');
  // A transform without arguments needs its brackets only as a method.
  assert.strictEqual(find('s("bd").', 'rev').snippet, 'rev()');
  assert.strictEqual(find('s("bd").jux(', 'rev').snippet, 'rev');
  const order = suggest('jux(re').map((entry) => entry.order).sort();
  assert.ok(order.indexOf('0rev') < order.indexOf('1real') && order.indexOf('1real') < order.indexOf('2ringsfreq'));
});

test('describes a suggestion with examples and a link', () => {
  const text = describe(suggest('s("bd").').find((entry) => entry.name === 'jux'));
  assert.match(text, /^`jux\(f\)` plays the original on the left/);
  assert.match(text, /```python\nd1 << \(\n  n\(.*\)\n  \.s\(.*\)\n  \.jux\(rev\)\n\)\n```/);
  assert.match(text, /\[Reference\]\(https:\/\/github\.com\/tado\/uzupy\/.*#jux-jux_by\)$/);
});

test('finds the names that a file defines', () => {
  const text = 'chords = "c"\ndef fade(p):\n    x = 1\nif x == 2: pass\nchords = "e"';
  assert.deepStrictEqual(ownNames(text), ['chords', 'fade', 'x']);
});

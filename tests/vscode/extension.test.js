const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { test } = require('node:test');

const ROOT = path.join(__dirname, '..', '..');
const source = (name) => require(path.join(ROOT, 'src/uzupy/vscode', name));
const { findBlock, isUzupySource } = source('blocks');
const { SOURCE, findProject, findUv, projectScript, runUv } = source('environment');
const { Session } = source('session');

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

test('looks upwards for a uv project that uses uzupy', (t) => {
  const top = fs.mkdtempSync(path.join(os.tmpdir(), 'uzupy-'));
  t.after(() => fs.rmSync(top, { recursive: true }));
  const make = (dir, text) => {
    fs.mkdirSync(path.join(top, dir), { recursive: true });
    if (text) fs.writeFileSync(path.join(top, dir, 'pyproject.toml'), text);
    return path.join(top, dir);
  };
  const songs = make('songs', '[project]\nname = "songs"\ndependencies = ["uzupy"]');
  assert.strictEqual(findProject(make('songs/live/2026')), songs);
  const other = make('songs/other', '[project]\nname = "x"\ndependencies = ["uzupy-tools"]');
  assert.strictEqual(findProject(other), null);
  assert.strictEqual(findProject(path.join(ROOT, 'examples')), ROOT);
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

test('gives the reason when uv fails', async () => {
  const lines = [];
  await assert.rejects(runUv(process.execPath, ['-e', 'console.error("Grüße ♪"); process.exit(2)'], (x) => lines.push(x)), /Grüße ♪/);
  assert.deepStrictEqual(lines, ['Grüße ♪']);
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

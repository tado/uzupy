// uzupy の実行ファイルを用意する。Python は探さず、環境づくりはすべて uv に任せる。
const { execFile, spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const readline = require('readline');

const WINDOWS = process.platform === 'win32';
const EXE = WINDOWS ? '.exe' : '';
// インストール元は package.json の repository だけに書く。
const SOURCE = `git+${require('./package.json').repository.url}`;

/**
 * ファイルのある場所から上へたどり、uzupy を使う uv プロジェクトを探す。
 * uv と同じく最も近い pyproject.toml だけを見る。無関係なプロジェクトなら null。
 */
function findProject(directory) {
  for (let dir = directory; ; dir = path.dirname(dir)) {
    const file = path.join(dir, 'pyproject.toml');
    if (fs.existsSync(file)) return /["']uzupy(?![\w-])/.test(fs.readFileSync(file, 'utf8')) ? dir : null;
    if (dir === path.dirname(dir)) return null;
  }
}

function projectScript(project) {
  return path.join(project, '.venv', WINDOWS ? 'Scripts' : 'bin', 'uzupy' + EXE);
}

/** Dock から起動した VS Code は PATH が短いことがあるので、uv の標準の場所も見る。 */
function findUv(configured, env = process.env, home = os.homedir()) {
  if (configured) return configured;
  const places = [
    ...(env.PATH ?? env.Path ?? '').split(path.delimiter),
    path.join(home, '.local', 'bin'), path.join(home, '.cargo', 'bin'),
    ...(WINDOWS ? [] : ['/opt/homebrew/bin', '/usr/local/bin']),
  ];
  return places.filter(Boolean).map((p) => path.join(p, 'uv' + EXE)).find((p) => fs.existsSync(p)) ?? null;
}

/** uv を実行し、途中の表示を onLog に渡す。失敗したら最後の行を理由にする。 */
function runUv(uv, args, onLog) {
  return new Promise((resolve, reject) => {
    const child = spawn(uv, args, { stdio: ['ignore', 'pipe', 'pipe'] });
    let last = '';
    for (const stream of [child.stdout, child.stderr]) {
      readline.createInterface({ input: stream }).on('line', (line) => {
        if (line.trim()) last = line.trim();
        onLog(line);
      });
    }
    child.once('error', reject);
    child.once('close', (status) => (status === 0 ? resolve() : reject(new Error(last || `uv が ${status} で終了しました`))));
  });
}

/** uv tool install で入れた uzupy。無ければ null。 */
function findTool(uv) {
  return new Promise((resolve) => {
    execFile(uv, ['tool', 'dir', '--bin'], (error, stdout) => {
      const script = error ? null : path.join(stdout.trim(), 'uzupy' + EXE);
      resolve(script && fs.existsSync(script) ? script : null);
    });
  });
}

module.exports = { SOURCE, findProject, findTool, findUv, projectScript, runUv };

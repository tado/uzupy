// Provides the uzupy executable. Never looks for Python: uv takes care of the whole environment.
const { execFile, spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const readline = require('readline');

const WINDOWS = process.platform === 'win32';
const EXE = WINDOWS ? '.exe' : '';
// The install source is written only once, as the repository in package.json.
const SOURCE = `git+${require('./package.json').repository.url}`;

/**
 * Looks upwards from the file for a uv project that uses uzupy.
 * Like uv, only considers the nearest pyproject.toml. Returns null for unrelated projects.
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

/** VS Code started from the Dock may have a short PATH, so the usual places for uv are checked too. */
function findUv(configured, env = process.env, home = os.homedir()) {
  if (configured) return configured;
  const places = [
    ...(env.PATH ?? env.Path ?? '').split(path.delimiter),
    path.join(home, '.local', 'bin'), path.join(home, '.cargo', 'bin'),
    ...(WINDOWS ? [] : ['/opt/homebrew/bin', '/usr/local/bin']),
  ];
  return places.filter(Boolean).map((p) => path.join(p, 'uv' + EXE)).find((p) => fs.existsSync(p)) ?? null;
}

/** Runs uv and passes its output to onLog. On failure, the last line becomes the reason. */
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
    child.once('close', (status) => (status === 0 ? resolve() : reject(new Error(last || `uv exited with ${status}`))));
  });
}

/** The uzupy installed with uv tool install, or null. */
function findTool(uv) {
  return new Promise((resolve) => {
    execFile(uv, ['tool', 'dir', '--bin'], (error, stdout) => {
      const script = error ? null : path.join(stdout.trim(), 'uzupy' + EXE);
      resolve(script && fs.existsSync(script) ? script : null);
    });
  });
}

module.exports = { SOURCE, findProject, findTool, findUv, projectScript, runUv };

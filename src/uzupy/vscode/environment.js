// Provides the uzupy executable. Everything stays in the folder with the songs: uv creates its environment there.
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const readline = require('readline');

const WINDOWS = process.platform === 'win32';
const EXE = WINDOWS ? '.exe' : '';
// The install source is written only once, as the repository in package.json.
const SOURCE = `git+${require('./package.json').repository.url}`;

/** Looks upwards for the nearest folder with a pyproject.toml, as uv does. Returns null if there is none. */
function findProject(directory) {
  for (let dir = directory; ; dir = path.dirname(dir)) {
    if (fs.existsSync(path.join(dir, 'pyproject.toml'))) return dir;
    if (dir === path.dirname(dir)) return null;
  }
}

function usesUzupy(project) {
  return /["']uzupy(?![\w-])/.test(fs.readFileSync(path.join(project, 'pyproject.toml'), 'utf8'));
}

/** The uv commands that add uzupy to a folder, making it a project first if it is not one yet. */
function setupCommands(folder, source = SOURCE) {
  // Without --python, uv may settle on an older Python that happens to be installed. The name is given because
  // uv would take it from the folder, which fails for names like "uzupy" or ones that are not in English.
  // Without --no-workspace, uv would change the pyproject.toml of a project further up.
  const init = ['init', '--bare', '--no-workspace', '--python', '3.12', '--name', 'songs', folder];
  const add = ['add', '--project', folder, source];
  return fs.existsSync(path.join(folder, 'pyproject.toml')) ? [add] : [init, add];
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

/**
 * Runs uv and passes its output to onLog. When uv fails, it prints an error and then its causes, from general
 * to specific. The last of these is the reason. An AbortSignal stops uv.
 */
function runUv(uv, args, onLog, signal) {
  return new Promise((resolve, reject) => {
    signal?.throwIfAborted();
    const child = spawn(uv, args, { stdio: ['ignore', 'pipe', 'pipe'] });
    signal?.addEventListener('abort', () => child.kill(), { once: true });
    let last = '';
    let reason = '';
    for (const stream of [child.stdout, child.stderr]) {
      readline.createInterface({ input: stream }).on('line', (line) => {
        if (line.trim()) last = line.trim();
        reason = /^\s*(?:error|cause): (.+)/.exec(line)?.[1] ?? reason;
        onLog(line);
      });
    }
    child.once('error', reject);
    child.once('close', (status) => {
      if (status === 0) resolve();
      else reject(new Error(reason || last || `uv exited with ${status}`));
    });
  });
}

module.exports = { SOURCE, findProject, findUv, projectScript, runUv, setupCommands, usesUzupy };

// Runs one uzupy process and talks to it with one JSON message per line.
const { spawn } = require('child_process');
const readline = require('readline');

class Session {
  /** onLog receives text to display, onExit is told when the process ends. */
  constructor(command, cwd, { onLog, onExit }) {
    this.pending = new Map();
    this.nextId = 1;
    this.closed = false;
    this.errors = [];
    this.process = spawn(command, ['--stdio'], {
      cwd,
      env: { ...process.env, PYTHONIOENCODING: 'utf-8' },
    });
    this.ready = new Promise((resolve, reject) => {
      this.process.once('error', (e) => finish(e.message));
      this.process.once('close', () => finish(this.errors.slice(-1)[0] || 'the process ended'));
      const finish = (reason) => {
        if (this.closed) return;
        this.closed = true;
        for (const settle of this.pending.values()) settle({ ok: false, error: `uzupy stopped: ${reason}` });
        this.pending.clear();
        reject(new Error(reason));
        onExit(this);
      };
      readline.createInterface({ input: this.process.stdout }).on('line', (line) => {
        let message;
        try {
          message = JSON.parse(line);
        } catch {
          return onLog(line);
        }
        if (message.type === 'ready') resolve(message);
        else if (message.type === 'log') onLog(message.text);
        else if (message.type === 'result') {
          this.pending.get(message.id)?.(message);
          this.pending.delete(message.id);
        }
      });
    });
    this.ready.catch(() => {});
    readline.createInterface({ input: this.process.stderr }).on('line', (line) => {
      if (line.trim()) this.errors.push(line);
      onLog(line);
    });
    this.process.stdin.on('error', () => {});
  }

  async run(request) {
    await this.ready;
    if (this.closed) return { ok: false, error: 'uzupy is not running' };
    const id = this.nextId++;
    return new Promise((resolve) => {
      this.pending.set(id, resolve);
      this.process.stdin.write(JSON.stringify({ id, ...request }) + '\n');
    });
  }

  stop() {
    this.process.kill();
  }
}

module.exports = { Session };

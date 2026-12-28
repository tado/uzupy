// Chooses the functions to suggest while typing. suggestions.json is made from the reference, see tests/suggestions.py.

const entries = require('./suggestions.json');

const STRING = /'''|"""|'|"/y;
const SLOT = /(?:^|[^\w.])(?:d(?:[1-9]|1[0-6])|p\([^()]*\))$/;

/**
 * Says what can be written at the end of the text before the cursor: a 'method' of a pattern after a dot, a method
 * of a 'slot' such as d1, or a 'function'. Returns null where nothing fits, as in strings, comments and numbers.
 */
function placeAt(text) {
  if (inStringOrComment(text)) return null;
  const line = text.slice(text.lastIndexOf('\n') + 1);
  const before = line.replace(/\w*$/, '');
  if (/^\d/.test(line.slice(before.length))) return null;
  if (/^\s*(?:from|import)\b/.test(line) || /\b(?:def|class|as|for|lambda)\s+$/.test(before)) return null;
  if (!before.endsWith('.')) return 'function';
  const owner = before.slice(0, -1).trimEnd();
  if (SLOT.test(owner)) return 'slot';
  if (owner === '' || owner.endsWith(')')) return 'method';
  const name = /(?:^|[^\w.])([A-Za-z_]\w*)$/.exec(owner)?.[1];
  return name && !modules(text).has(name) ? 'method' : null;
}

function inStringOrComment(text) {
  let i = 0;
  while (i < text.length) {
    if (text[i] === '#') {
      const end = text.indexOf('\n', i);
      if (end < 0) return true;
      i = end;
    }
    STRING.lastIndex = i;
    const quote = STRING.exec(text)?.[0];
    i += quote?.length ?? 1;
    if (!quote) continue;
    while (!text.startsWith(quote, i)) {
      if (i >= text.length) return true;
      // A string in single quotes that is not closed ends with its line.
      if (quote.length === 1 && text[i] === '\n') break;
      i += text[i] === '\\' ? 2 : 1;
    }
    if (text[i] !== '\n') i += quote.length;
  }
  return false;
}

/** The names of imported modules, as in import numpy as np. Their functions are not those of a pattern. */
function modules(text) {
  const names = new Set();
  for (const [, list] of text.matchAll(/^[ \t]*import[ \t]+([^#\n]+)/gm)) {
    for (const item of list.split(',')) names.add(item.trim().split(/\s+as\s+/).pop().split('.')[0]);
  }
  return names;
}

/**
 * What to suggest at the end of the text: the entries for this place, each with the snippet to insert. Among names that
 * fit equally well, functions come before controls where a transform is likely, and add-ons for SuperDirt come last.
 */
function suggest(text) {
  const place = placeAt(text);
  const rank = (kind) => (kind === 'add-on' ? 2 : kind === 'control' && place === 'function' ? 1 : 0);
  return entries
    .filter((entry) => entry[place])
    .map((entry) => ({ ...entry, place, snippet: entry[place], order: `${rank(entry.kind)}${entry.name}` }));
}

/** The names that the file gives to its own values and functions. */
function ownNames(text) {
  const found = text.matchAll(/^[ \t]*(?:def[ \t]+([A-Za-z_]\w*)|([A-Za-z_]\w*)[ \t]*=(?!=))/gm);
  return [...new Set([...found].map(([, f, value]) => f ?? value))];
}

/** The description that appears next to a suggestion, as Markdown. */
function describe({ text, examples, link }) {
  const code = examples.length ? `\n\n\`\`\`python\n${examples.join('\n\n')}\n\`\`\`` : '';
  return `${text}${code}\n\n[Reference](${link})`;
}

module.exports = { describe, ownNames, placeAt, suggest };

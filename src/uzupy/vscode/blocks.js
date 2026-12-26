// Finds the block to run from the cursor position. Line numbers start at 0.

/**
 * Returns the lines around the cursor up to the nearest blank lines. A selection is used as it is.
 * @returns {{start: number, end: number, code: string} | null} null on a blank line
 */
function findBlock(lines, from, to = from) {
  const blank = (i) => lines[i].trim() === '';
  let start = from;
  let end = to;
  if (from === to) {
    if (blank(from)) return null;
    while (start > 0 && !blank(start - 1)) start--;
    while (end < lines.length - 1 && !blank(end + 1)) end++;
  } else {
    while (start < end && blank(start)) start++;
    while (end > start && blank(end)) end--;
    if (blank(start)) return null;
  }
  return { start, end, code: lines.slice(start, end + 1).join('\n') };
}

/** Whether the file imports uzupy. The keys are left alone in other Python files. */
function isUzupySource(text) {
  return /^[ \t]*(?:from|import)[ \t]+uzupy\b/m.test(text);
}

module.exports = { findBlock, isUzupySource };

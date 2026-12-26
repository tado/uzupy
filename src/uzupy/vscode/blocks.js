// カーソル位置から、実行するブロックの範囲を決める。行番号は 0 から数える。

/**
 * 空行で区切られたまとまりを返す。範囲を選択しているときは、その行をそのまま使う。
 * @returns {{start: number, end: number, code: string} | null} 空行の上なら null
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

/** uzupy を import しているファイルか。ほかの Python ファイルではキーを奪わない。 */
function isUzupySource(text) {
  return /^[ \t]*(?:from|import)[ \t]+uzupy\b/m.test(text);
}

module.exports = { findBlock, isUzupySource };

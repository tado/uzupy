// Creates the folder of a new project, with uzupy, its environment and a first song.
const fs = require('fs');
const path = require('path');
const { setupCommands } = require('./environment');

const NAME = 'my-uzu-songs';
const SONG = 'song.py';
// The code is the same as in the README.
const FIRST_PATTERNS = `from uzupy import *

d1 << s("bd*4")

d2 << s("hh*8").gain("1.0 1.3")
`;

/** Says what is wrong with the name of a project, which is also the name of its folder. A good name gives undefined. */
function checkName(name, parent) {
  const folder = name.trim();
  if (!folder) return 'Enter a name for the project.';
  if (/[<>:"/\\|?*\x00-\x1f]/.test(folder)) return 'The name cannot contain any of these: < > : " / \\ | ? *';
  if (/^\.|\.$/.test(folder)) return 'The name cannot start or end with a dot.';
  if (parent && fs.existsSync(path.join(parent, folder))) {
    return `There is already a folder or file named ${folder} in ${parent}. Enter another name.`;
  }
}

/**
 * Creates the project and resolves to the path of its first song. run(args) runs uv. If that fails, the new folder
 * is removed again, so that the same name works on the next try.
 */
async function createProject(parent, name, run, source) {
  const folder = path.join(parent, name.trim());
  // Fails if the folder exists, so nothing that was there before is changed or removed.
  fs.mkdirSync(folder);
  try {
    for (const args of setupCommands(folder, source)) await run(args);
    const song = path.join(folder, SONG);
    fs.writeFileSync(song, FIRST_PATTERNS);
    return song;
  } catch (e) {
    await fs.promises.rm(folder, { recursive: true, force: true, maxRetries: 5 }).catch(() => {});
    throw e;
  }
}

module.exports = { FIRST_PATTERNS, NAME, checkName, createProject };

# uzupy

[![test](https://github.com/tado/uzupy/actions/workflows/test.yml/badge.svg)](https://github.com/tado/uzupy/actions/workflows/test.yml)

Uzu language for live coding algorithmic patterns in Python.

Uzu languages are the family of pattern languages around [TidalCycles](https://tidalcycles.org/), such as [Strudel](https://strudel.cc/).
In uzupy, Python computes the patterns and [SuperDirt](https://github.com/musikinformatik/SuperDirt) makes the sound.

[![Live coding with uzupy in VS Code](https://img.youtube.com/vi/H4EiYCjV6LA/maxresdefault.jpg)](https://www.youtube.com/watch?v=H4EiYCjV6LA)

▶ [Watch uzupy in action on YouTube](https://www.youtube.com/watch?v=H4EiYCjV6LA)

```python
from uzupy import *

d1 << s("bd*4")

d2 << (
    s("hh*8")
    .sometimes_by(0.2, fast(2))
    .room(0.3)
    .jux(rev)
)
```

This is an early, minimal version. See [what is included](#what-is-included) for the functions you can use.

## Installation

[uv](https://docs.astral.sh/uv/) sets up the whole environment. You do not need to install Python yourself.

1. Install uv by following the [official documentation](https://docs.astral.sh/uv/getting-started/installation/).

2. Install uzupy. uv also provides Python if needed.

   ```bash
   uv tool install git+https://github.com/tado/uzupy
   ```

3. Add the extension to VS Code.

   ```bash
   uzupy vscode
   ```

   If `uzupy` is not found, run `uv tool update-shell` and open a new terminal.

4. To hear anything, you also need [SuperCollider and SuperDirt](https://tidalcycles.org/docs/getting-started/tidal_start/).

To update, run these two commands.

```bash
uv tool upgrade uzupy
```

```bash
uzupy vscode
```

## Playing

1. Start SuperDirt in SuperCollider (port 57120).
2. In VS Code, create a Python file that starts with `from uzupy import *`, or open `examples/first.py`.
3. Put the cursor inside a block and press **Control+Enter**.

| Key | Action |
|---|---|
| Control+Enter | Run the block between blank lines, or the selected lines |
| Control+Alt+H (Control+Option+H on a Mac) | Stop all sound |

- Other patterns keep playing. If the code has a mistake, the error appears on that line and the previous pattern keeps playing.
- The keys only work in files that import `uzupy`.
- If you run something that never ends, use "uzupy: Restart" from the Command Palette.

Without VS Code, run `uzupy` in a terminal for an interactive session.

### Using other Python packages

Make the folder with your songs a uv project, and the files in it run in that project's environment.

```bash
uv init songs
```

```bash
cd songs && uv add git+https://github.com/tado/uzupy
```

The extension looks upwards from the file for the nearest `pyproject.toml`. If it mentions uzupy, that project's
environment is used, and uv creates it if it does not exist yet. Otherwise the extension uses the uzupy
installed with `uv tool install`.

## Coming from Tidal

| Tidal | uzupy |
|---|---|
| `d1 $ s "bd sn"` | `d1 << s("bd sn")` |
| `# room 0.5 # delay 0.8` | `.room(0.5).delay(0.8)` |
| `\|+ note "0 7"` | `.add(note("0 7"))` |
| `\|+\| note "0 7"` / `+\| note "0 7"` | `.add(note("0 7"), how="both")` / `how="right"` |
| `# lpf (range 400 8000 sine)` | `.lpf(sine.range(400, 8000))` |
| `# note (scale "yu" "0 .. 4")` | `.note(scale("yu", "0 .. 4"))` |
| `arp "<up down>" $ n "c'maj e'min7" # s "superpiano"` | `n("c'maj e'min7").s("superpiano").arp("<up down>")` |
| `# pF "myparam" 0.3` | `.ctrl(myparam=0.3)` |
| `jux rev $ ...` | `.jux(rev)` |
| `every 3 (rev . fast 2) $ ...` | `.every(3, fast(2).rev())` |
| `every 3 (# room 0.9) $ ...` | `.every(3, room(0.9))` |
| `off 0.125 (\|+ note 12) $ ...` | `.off(1/8, add(note(12)))` |
| `n ("0 1" + "<0 3>")` | `n(mini("0 1") + "<0 3>")` |

Mind the order: Tidal applies functions from bottom to top, uzupy from top to bottom.

## What is included

- **Mini-notation**: `[a b]` `[a, b]` `<a b>` `{a b c}%4` `*` `/` `!` `@` `_` `~` `?` `|` `.` `..` `(3,8,2)` `bd:3`, and note names (`c4` `ef5`)
- **Chords**: `note("c'maj e'min7")`, with all 134 chord names from Tidal, listed in `src/uzupy/chords.py`. Add `'i` to invert, `'o` to open, `'d1` to drop a note and `'5` to set the number of notes, as in `c'maj'5'i`. For a chord two cycles long, write `[c'maj]/2`
- **Transforms**: `fast` `slow` `early` `late` `rev` `every` `off` `superimpose` `jux` `arp` `degrade_by` `sometimes_by` `sometimes`
- **Combining**: `stack` `cat` `seq` `timecat`, and `set` `add` `sub` `mul` `div`
- **Continuous signals**: `sine` `cosine` `saw` `isaw` `tri` `square` `rand` `irand`, with `.range()` and `.segment()`
- **Scales**: `scale("major", "0 .. 7")`, with all 76 scales from Tidal. The names are listed in `src/uzupy/scales.py`
- **Playing**: `d1` to `d12`, `.silence()` `.mute()` `.unmute()`, and `hush()` `setcps()` `superdirt(port=...)`
- **Controls**: listed in `src/uzupy/controls.py`. Send anything else with `.ctrl(name=value)`

If you run just a pattern, such as `s("bd*4").every(2, rev)`, the events of its first cycle appear under `uzupy` in the Output panel.

Not included yet: other transforms such as `chop` and `ply`, MIDI, Ableton Link and 31-EDO, among others.

## Structure

```
src/uzupy/
├── core/          time, events and patterns, continuous signals and randomness
├── mini.py        the mini-notation parser
├── chords.py      chords such as c'maj, and the arp modes
├── scales.py      scale and the table of scales
├── lookup.py      finds names and suggests similar ones
├── controls.py    s, note, room and so on
├── transforms.py  lets you pass rev or fast(2) as an argument, as in jux(rev)
├── engine.py      the clock and scheduler, d1 to d12
├── outputs/       OSC and SuperDirt
├── live.py        receives code from the editor
├── editor.py      builds and installs the VS Code extension
└── vscode/        the VS Code extension
```

## Development

```bash
git clone https://github.com/tado/uzupy
```

`uv run` provides Python and the environment.

```bash
uv run python -m unittest
```

```bash
node --test tests/vscode/*.test.js
```

On GitHub, the same tests run on Linux, Windows and macOS for every pull request and every push to main.

After changing the extension, reinstall it with `uv run uzupy vscode` and reload the VS Code window.

`tests/golden/tidal.json` holds events returned by the real Tidal. uzupy is checked against them, including the random functions.
After adding cases, regenerate it with `uv run python -m tests.golden.generate` (needs ghci and Tidal).

## Credits

uzupy builds on [TidalCycles](https://tidalcycles.org/) by Alex McLean and contributors, and parts of it are derived
from the [Tidal source code](https://codeberg.org/uzu/tidal) (version 1.10, GPL-3.0-or-later):

- **Scales** (`src/uzupy/scales.py`): the table of names and notes, taken from Tidal's `Scales.hs`, copyright lvm (Mauro) and contributors
- **Chords** (`src/uzupy/chords.py`): the table of names and notes, taken from Tidal's `Chords.hs`, and the chord modifiers
- **Random functions** (`src/uzupy/core/signal.py`): a port of Tidal's formula, so that they give the same values
- **Patterns, transforms, `arp` and the mini-notation**: written in Python to behave like Tidal, with its source as a reference

The sound comes from [SuperDirt](https://github.com/musikinformatik/SuperDirt), a separate program that you install yourself.

## License

GPL-3.0-or-later, the same license as Tidal. See [LICENSE](LICENSE) for the full text.

The license covers the code of uzupy, not the music you make with it.

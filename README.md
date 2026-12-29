![uzupy](docs/banner.png)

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

uzupy is set up inside one folder, where you keep your songs. The extension for VS Code creates this folder for you, or you can do it [by hand with uv](#by-hand-with-uv). To hear anything, you also need [SuperDirt](#superdirt).

Your other Python environments are not affected, and you do not need to install Python yourself.

### With VS Code

1. Install uv by following the [official documentation](https://docs.astral.sh/uv/getting-started/installation/), and [Git](https://git-scm.com/). The extension uses both, but you do not have to run them yourself.

2. Install [uzupy for VS Code](https://marketplace.visualstudio.com/items?itemName=tadokoro.uzupy) from the Marketplace: in VS Code, open the Extensions view, search for `uzupy` and click **Install**.

3. Open the Command Palette with **Control+Shift+P** (**Command+Shift+P** on a Mac) and run **uzupy: Create New Project**.

   - Type a name for the project, such as `my-uzu-songs`.
   - Choose the folder in which to create it.
   - Wait while uv sets up uzupy and Python in the new folder. The first time takes longer, since Python is downloaded if needed.

4. Click **Open Project**. The file `song.py` opens, with two patterns to start with.

   If VS Code shows a bar about Restricted Mode, click **Manage** and then **Trust**. If it asks whether you trust the authors, answer yes. The extension does not run otherwise.

### By hand with uv

These steps create the folder in a terminal, for example if you do not use VS Code.

1. Install uv by following the [official documentation](https://docs.astral.sh/uv/getting-started/installation/), and [Git](https://git-scm.com/).

2. Create a folder for your songs. You can give it any name except `uzupy`. `--python 3.12` means Python 3.12 or newer, which uv downloads if needed.

   ```bash
   uv init --bare --python 3.12 my-uzu-songs
   ```

   ```bash
   cd my-uzu-songs
   ```

3. Add uzupy to the folder.

   ```bash
   uv add git+https://github.com/tado/uzupy
   ```

To play in VS Code, install the extension as in step 2 of [With VS Code](#with-vs-code). Then choose **File > Open Folder**, open `my-uzu-songs` and trust it as in step 4.

uzupy also contains a copy of the extension. This installs it without the Marketplace:

```bash
uv run uzupy vscode
```

Without VS Code, run `uv run uzupy` in the folder for an interactive session.

### SuperDirt

SuperDirt makes the sound. Install [SuperCollider and SuperDirt](https://tidalcycles.org/docs/getting-started/tidal_start/) by following the guide of TidalCycles.

### Updating

To update uzupy, run this in the folder with your songs, and then "uzupy: Restart" from the Command Palette.

```bash
uv sync --upgrade-package uzupy
```

VS Code updates the extension if it comes from the Marketplace. If you installed it with `uv run uzupy vscode`, run that command again after updating uzupy, and reload the VS Code window. To change to the Marketplace, uninstall the extension in the Extensions view first and then install it from there. Otherwise VS Code does not update it.

### Removing

uzupy and its environment are in `.venv` in the folder with your songs, so deleting the folder removes them. Python itself and the download cache are kept by uv and shared between projects. Remove the extension in the Extensions view of VS Code.

If you installed uzupy earlier with `uv tool install`, you can remove that copy with `uv tool uninstall uzupy`.

## Playing

### Your first pattern

1. Start SuperDirt in SuperCollider by running `SuperDirt.start`. uzupy sends to port 57120, the default.

2. In VS Code, open the file `song.py` in your project. It contains these two patterns.

   ```python
   from uzupy import *

   d1 << s("bd*4")

   d2 << s("hh*8").gain("1.0 1.3")
   ```

   If you created the folder by hand, click **New File** in the Explorer on the left, name the file `song.py` and type this into it. Any name that ends in `.py` will do.

3. Put the cursor on the `d1` line and press **Control+Enter**. A kick drum starts to play.

4. Do the same on the `d2` line. A hi-hat joins in while the kick drum keeps playing.

5. Change `bd*4` to `bd(3,8)` and press **Control+Enter** on that line again. The rhythm changes without stopping.

6. Press **Control+Alt+H** (**Control+Option+H** on a Mac) to stop all sound.

### Keys

| Key | Action |
|---|---|
| Control+Enter | Run the block between blank lines, or the selected lines |
| Control+Alt+H (Control+Option+H on a Mac) | Stop all sound |

- Other patterns keep playing. If the code has a mistake, the error appears on that line and the previous pattern keeps playing.
- The keys only work in files that import `uzupy`.
- While you type, the extension suggests functions with a description and examples. If you only see the names, press Control+Space or click the arrow next to the name.
- If you run something that never ends, use "uzupy: Restart" from the Command Palette.

### A longer example

This is [`examples/first.py`](examples/first.py), with drums, chords, a scale and an arpeggio. Copy it into a new file in your folder and run the blocks one at a time, from top to bottom.

```python
# Put the cursor inside a block and press Control+Enter to run it.
# To stop, press Control+Alt+H (Control+Option+H on a Mac) or run hush() at the end.
from uzupy import *

setcps(125 / 60 / 4)

d1 << s("bd*4").gain(1.1)

# Rarely: doubles a random quarter of the hi-hats
d2 << (
    s("hh*8")
    .gain("1.2 1.4")
    .rarely(fast(2))
    .pan(rand)
)

d3 << s("~ cp").room(0.3).size(0.8)

# The chords for d4 and d6, one per cycle. Run this block before them.
# c4'min7 is a C minor seventh. 'ii inverts a chord twice.
chords = "<c4'min7 af3'maj7 ef3'maj7'ii bf3'dom7>"

# Chords
d4 << (
    s("superpiano(<3 5>,8)")
    .note(chords)
    .lpf(sine.slow(4).range(400, 4000))
    .legato(0.8)
    .jux(rev)
)

# Scale: random steps of a minor pentatonic scale
d5 << (
    s("supersaw(9, 16)")
    .note("c3")
    .add(note(scale("minPent", irand(10))))
    .lpf(sine.slow(4).range(400, 4000)).resonance(0.3)
)

# Arpeggio: arp plays the notes of each chord one after another
# Often: moves a random three quarters of them up an octave
d6 << (
    s("superpwm*4")
    .note(chords)
    .arp("<up down converge updown>")
    .often(add(note(12)))
    .gain(0.9)
    .room(0.4).size(0.8)
)

# Iter: the right side starts 1/16 further into the pattern each cycle,
# so it drifts against the left and is back in step after 16 cycles
d7 << (
    s("arpy(7,16,1)")
    .n("0 3 5 2")
    .gain(1.0)
    .jux(iter(16))
    .lpf(rand.range(200, 8000)).resonance(0.2)
)

d1.silence()

hush()
```

### Playing in time with other apps

[Ableton Link](docs/link.md) is built in. Run this line and switch on Link in Ableton Live or another app on the same network, and they share the tempo and the bars.

```python
enable_link()
```

Link can also be [on from the start](docs/link.md#on-from-the-start). To play in 3/4 or the like, [change the number of beats in a cycle](docs/link.md#beats-in-a-cycle).

You can also [play MIDI devices and use the knobs of a controller](docs/midi.md).

[`examples/ableton_live.py`](examples/ableton_live.py) does both: Live plays drums, a bass, a pad and an arpeggio over MIDI, and SuperDirt plays along. [Playing Ableton Live](docs/midi.md#playing-ableton-live) shows how to set up Live for it.

### Other folders and packages

Your folder is an ordinary uv project. To use another Python package in your songs, add it there, for example with `uv add numpy`, and run "uzupy: Restart".

The extension looks upwards from the file for the nearest `pyproject.toml` and uses the environment of that project.
If uzupy is not set up there yet, it offers to do so when you run a block, so for another folder you can skip the uv commands above.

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
| `s (segment 8 $ choose ["bd","sn"])` | `s(choose("bd", "sn").segment(8))` |
| `# n (cycleChoose [0,2,7])` | `.n(cycle_choose(0, 2, 7))` |
| `# n (wchoose [(0,3),(2,1)])` | `.n(wchoose((0, 3), (2, 1)))` |
| `# pF "myparam" 0.3` | `.ctrl(myparam=0.3)` |
| `jux rev $ ...` | `.jux(rev)` |
| `jux (iter 16) $ ...` | `.jux(iter(16))` |
| `rev $ chop 8 $ ...` | `.chop(8).rev()` |
| `every 3 (rev . fast 2) $ ...` | `.every(3, fast(2).rev())` |
| `every 3 (# room 0.9) $ ...` | `.every(3, room(0.9))` |
| `off 0.125 (\|+ note 12) $ ...` | `.off(1/8, add(note(12)))` |
| `n ("0 1" + "<0 3>")` | `n(mini("0 1") + "<0 3>")` |
| `\|% n 4` / `\|< n 4` | `.mod(n(4))` / `.keep(n(4))` |
| `euclid 3 8 $ ...` / `euclidOff 3 8 2 $ ...` | `.euclid(3, 8)` / `.euclid(3, 8, 2)` |
| `struct "t f t t" $ ...` | `.struct("t f t t")` |
| `# pan (slow 4 $ smooth "0 1 0.5")` | `.pan(smooth("0 1 0.5").slow(4))` |
| `p "drums" $ s "bd sn"` | `p("drums") << s("bd sn")` |
| `once $ s "trump"` | `once << s("trump")` |
| `solo 1` / `unsolo 1` / `mute 1` | `d1.solo()` / `d1.unsolo()` / `d1.mute()` |
| `d1 $ s "bd*4" # cps "<0.5 0.6>"` | `d1 << s("bd*4").cps("<0.5 0.6>")` |
| `xfade 1 $ s "hh*8"` / `xfadeIn 1 8 $ s "hh*8"` | `xfade(1) << s("hh*8")` / `xfade_in(1, 8) << s("hh*8")` |
| `jumpIn' 1 2 $ s "hh*8"` | `jump_in(1, 2, aligned=True) << s("hh*8")` |
| `t1 (waitT (xfadeIn 8) 4) $ s "hh*8"` | `wait_t(xfade_in(1, 8), 4) << s("hh*8")` |
| `# nTake "a" [0,2,3]` / `# nCount "a"` | `.n(take("a", [0, 2, 3]))` / `.n(count("a"))` |
| `setF "a" 3`, then `# n "^a"` | `set_state("a", 3)`, then `.n("^a")` |
| `drawLine "a b*2"` | `draw_line("a b*2")` |
| `setbpm 125` / `enableLink` | `setbpm(125)` / `enable_link()` |

Mind the order: Tidal applies functions from bottom to top, uzupy from top to bottom.

[Coming from Tidal](docs/coming-from-tidal.md) lists everything else in the order of Tidal's own reference, together with the few differences.

## What is included

The [reference](docs/reference.md) describes every function with an example. In short:

- **Mini-notation**: `[a b]` `[a, b]` `<a b>` `{a b c}%4` `*` `/` `!` `@` `_` `~` `?` `|` `.` `..` `(3,8,2)` `bd:3` `^name`, and note names (`c4` `ef5`)
- **Chords**: `note("c'maj e'min7")`, with all 134 chord names from Tidal, listed in `src/uzupy/chords.py`. Add `'i` to invert, `'o` to open, `'d1` to drop a note and `'5` to set the number of notes, as in `c'maj'5'i`. For a chord two cycles long, write `[c'maj]/2`
- **Combining**: `stack` `cat` `seq` `timecat` `randcat` `wrandcat` `append` `wedge` `run` `scan`, and `set` `keep` `add` `sub` `mul` `div` `mod`
- **Time**: `fast` `slow` `hurry` `early` `late` `rev` `zoom` `compress` `within` `inside` `outside` `press` `swing` `rolled` `off` `echo` `ghost` `jux` `jux_by` `spin` `weave` `play_for` and more. Times can be written as `"q"` for a quarter of a cycle, `"e"` for an eighth and so on
- **Repeating, cutting and shuffling**: `ply` `stutter` `stripe` `iter` `palindrome` `linger` `trunc` `chunk` `into` `bite` `ribbon` `reset` `restart` `shuffle` `scramble` `rot` `superimpose` `layer` `arp` `spread` `step` and more
- **Conditions**: `every` `when` `whenmod` `sometimes` `often` `rarely` `some_cycles` `fix` `contrast` `squeeze` `select` and more
- **Rhythms**: `struct` `euclid` `euclid_full` `distrib` `beat` `mask` `sew` `stitch` `binary` `ascii` `necklace` and more
- **Samples**: `chop` `striate` `slice` `splice` `randslice` `chew` `loop_at` `smash` `gap` `grain`
- **Continuous signals**: `sine` `cosine` `saw` `isaw` `tri` `square` `env_l` `rand` `irand` `perlin` `normal`, with `.range()` and `.segment()`, and `smooth` to glide between the values of a pattern
- **Random choice**: `choose` `cycle_choose` `wchoose` `degrade_by` `randrun` `markov_pat`. Each option of `choose` is a single value. To pick from a Python list, write `choose(*names)`
- **Scales**: `scale("major", "0 .. 7")`, with all 76 scales from Tidal, listed by `scale_list`. Add your own with `get_scale`, or change one with `scale_with`
- **Whole pieces**: `ur` `seq_p` `seq_p_loop` `fade_in` `fade_out`
- **Playing**: `d1` to `d16`, `p("any name")`, `.silence()` `.mute()` `.unmute()` `.solo()` `.unsolo()`, and `unmute_all()` `unsolo_all()` `once` `hush()` `panic()` `setcps()` `setbpm()` `reset_cycles()` `set_cycle()` `superdirt(port=...)`. `all` applies a transform to everything. A pattern with `.qtrigger()` starts from its beginning when you run it. `d1` to `d12` each have effects such as `room` and `delay` of their own, and all other slots share those of `d1` unless you set `.orbit()`
- **Transitions**: `xfade` `clutch` `interpolate` `anticipate`, each with a version that takes the number of cycles (`xfade_in`), and `jump` `jump_in` `jump_mod` `wait` `wait_t` `wash` `wash_in` `mortal` `histpan`. As in Tidal, `interpolate` stays tied to the old pattern even after it has finished, so the new one only sounds where the old one does. To end that, run the new pattern again with `d1 <<`
- **State**: `take` `count` `count_to` give a new value to every event that is played. `set_state` stores a value or a pattern, and `"^name"` reads it
- **Ableton Link**: `enable_link()` keeps uzupy in time with Ableton Live and other apps on the network, and `disable_link()` ends it. See [Ableton Link](docs/link.md)
- **MIDI**: play devices with `.s("midi")` and `midichan` `cc` `ccn` `ccv` and so on, and use the knobs of a controller with `ctrl_in(23)` or `"^23"`. See [MIDI](docs/midi.md)
- **Drawing**: `draw_line` prints a pattern as text
- **Controls**: the effects and synth parameters of SuperDirt, listed in `src/uzupy/controls.py`. Send anything else with `.ctrl(name=value)`. With control busses, such as `.lpfbus(1, sine.range(200, 4000).segment(64))`, they change while a sound is playing

If you run just a pattern, such as `s("bd*4").every(2, rev)`, the events of its first cycle appear under `uzupy` in the Output panel.

Not included yet: functions that work with the steps of a pattern, such as `stepcat`, and a few others. [Coming from Tidal](docs/coming-from-tidal.md#not-included) lists them, with other ways to write some of them.

## Structure

```
src/uzupy/
├── core/          time, events and patterns, continuous signals, randomness and state
├── library/       the other functions of Tidal's reference, one file per chapter
├── mini.py        the mini-notation parser
├── chords.py      chords such as c'maj, and the arp modes
├── scales.py      scale and the table of scales
├── lookup.py      finds names and suggests similar ones
├── controls.py    s, note, room and so on
├── transforms.py  lets you pass rev or fast(2) as an argument, as in jux(rev)
├── clock.py       the tempo and the count of cycles, alone or with Ableton Link
├── engine.py      the scheduler, d1 to d16, p and once
├── transitions.py xfade and other ways to change patterns
├── draw.py        draw_line
├── outputs/       OSC and SuperDirt
├── inputs.py      receives values from outside, such as those of knobs
├── settings.py    reads the settings of a folder from its pyproject.toml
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

After changing the extension, install your version with `uv run uzupy vscode` and reload the VS Code window. It replaces the one from the Marketplace, and VS Code no longer updates it. To go back, uninstall it and install it from the Marketplace again.

`tests/golden/tidal.json` holds events returned by the real Tidal. uzupy is checked against them, including the random functions.
After adding cases, regenerate it with `uv run python -m tests.golden.generate` (needs ghci and Tidal).

## Credits

uzupy builds on [TidalCycles](https://tidalcycles.org/) by Alex McLean and contributors, and parts of it are derived
from the [Tidal source code](https://codeberg.org/uzu/tidal) (version 1.10, GPL-3.0-or-later):

- **Scales** (`src/uzupy/scales.py`): the table of names and notes, taken from Tidal's `Scales.hs`, copyright lvm (Mauro) and contributors
- **Chords** (`src/uzupy/chords.py`): the table of names and notes, taken from Tidal's `Chords.hs`, and the chord modifiers
- **Random functions** (`src/uzupy/core/signal.py` and `src/uzupy/library/randomness.py`): a port of Tidal's formula, so that they give the same values
- **Patterns, transforms, transitions, `arp` and the mini-notation**: written in Python to behave like Tidal, with its source as a reference

The sound comes from [SuperDirt](https://github.com/musikinformatik/SuperDirt), a separate program that you install yourself.

[Ableton Link](https://github.com/Ableton/link) is used through [LinkPython-extern](https://github.com/thegamecracks/link-python), which uv installs together with uzupy.

## License

GPL-3.0-or-later, the same license as Tidal. See [LICENSE](LICENSE) for the full text.

Ableton Link has a license of its own, GPL-2.0-or-later, which allows this use.

The license covers the code of uzupy, not the music you make with it.

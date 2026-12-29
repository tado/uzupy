# uzupy for VS Code

Live code music in Python. You write short patterns, run them one block at a time with **Control+Enter**, and change them while the music keeps playing.

[uzupy](https://github.com/tado/uzupy) belongs to the family of pattern languages around [TidalCycles](https://tidalcycles.org/), such as [Strudel](https://strudel.cc/). Python computes the patterns and [SuperDirt](https://github.com/musikinformatik/SuperDirt) makes the sound.

[![Live coding with uzupy in VS Code](https://img.youtube.com/vi/H4EiYCjV6LA/maxresdefault.jpg)](https://www.youtube.com/watch?v=H4EiYCjV6LA)

▶ [Watch uzupy in action on YouTube](https://www.youtube.com/watch?v=H4EiYCjV6LA)

## Installation

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Git](https://git-scm.com/). The extension uses them to set up uzupy. You do not need to install Python yourself.

2. Install this extension.

3. Install [SuperCollider and SuperDirt](https://tidalcycles.org/docs/getting-started/tidal_start/), which make the sound.

## Your first pattern

1. Start SuperDirt in SuperCollider by running `SuperDirt.start`.

2. In VS Code, open the Command Palette with **Control+Shift+P** (**Command+Shift+P** on a Mac) and run **uzupy: Create New Project**.

   - Type a name for the project, such as `my-uzu-songs`.
   - Choose the folder in which to create it.
   - Wait while uv sets up uzupy and Python in the new folder. The first time takes longer, since Python is downloaded if needed.

3. Click **Open Project**. The file `song.py` opens, which contains these two patterns.

   If VS Code asks whether you trust the authors, answer yes. If it shows a bar about Restricted Mode, click **Manage** and then **Trust**. The extension does not run otherwise.

   ```python
   from uzupy import *

   d1 << s("bd*4")

   d2 << s("hh*8").gain("1.0 1.3")
   ```

4. Put the cursor on the `d1` line and press **Control+Enter**. A kick drum starts to play.

5. Do the same on the `d2` line. A hi-hat joins in while the kick drum keeps playing.

6. Change `bd*4` to `bd(3,8)` and press **Control+Enter** on that line again. The rhythm changes without stopping.

7. Press **Control+Alt+H** (**Control+Option+H** on a Mac) to stop all sound.

If you hear nothing, look at **uzupy** in the Output panel. It says whether SuperDirt was found.

The project is a folder for your songs, and you can add as many Python files to it as you like. If you already have a folder, open it and run a block. The extension then offers to set up uzupy there. You can also do this [with uv in a terminal](https://github.com/tado/uzupy#installation).

## Keys and commands

| Command | Key | What it does |
|---|---|---|
| uzupy: Create New Project | | Creates a folder with uzupy and a first file, `song.py` |
| uzupy: Run Block | Control+Enter | Runs the block between blank lines, or the selected lines |
| uzupy: Stop All Sound (hush) | Control+Alt+H (Control+Option+H on a Mac) | Stops all sound |
| uzupy: Restart | | Ends uzupy, for example if you run something that never ends. The next block starts it again |

- Control+Enter is the same on a Mac, not Command+Enter.
- If the code has a mistake, the error appears on that line and the previous pattern keeps playing.
- The keys only work in Python files that import `uzupy`.

## Suggestions

While you type, the extension suggests the functions of uzupy: after a dot, as in `s("bd*4").ju`, those that change a pattern, and elsewhere those that stand on their own.

- Press **Enter** or **Tab** to insert one. If it has arguments, type the first one and press **Tab** to go to the next.
- Each has a description and most have an example. If you do not see them, press **Control+Space** or click the arrow next to the name.
- They only appear in Python files that import `uzupy`, and also when uzupy is not running.

Controls of the busses and the numbered ones of `superfm` are not suggested. The [reference](https://github.com/tado/uzupy/blob/main/docs/reference.md) has all of them.

## Updating

VS Code updates the extension. uzupy itself is in the folder with your songs. To update it, run this command there, and then "uzupy: Restart" from the Command Palette.

```bash
uv sync --upgrade-package uzupy
```

## Settings

- `uzupy.uvPath` is the path to uv. You only need it if the extension does not find uv by itself.
- `uzupy.suggestions` turns the suggestions on or off. They are on by default.

## Learn more

- [A longer example](https://github.com/tado/uzupy/blob/main/examples/first.py) with drums, chords, a scale and an arpeggio
- [Reference](https://github.com/tado/uzupy/blob/main/docs/reference.md) of every function, with examples
- [Coming from Tidal](https://github.com/tado/uzupy/blob/main/docs/coming-from-tidal.md)
- [Playing in time with Ableton Live and other apps](https://github.com/tado/uzupy/blob/main/docs/link.md)
- [MIDI devices and controllers](https://github.com/tado/uzupy/blob/main/docs/midi.md)

Something does not work? Please [open an issue](https://github.com/tado/uzupy/issues).

## License

GPL-3.0-or-later. The license covers the code of uzupy, not the music you make with it.

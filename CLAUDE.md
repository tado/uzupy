# uzupy

A port of TidalCycles' pattern language to Python. Python computes the patterns and sends OSC to SuperDirt, which makes the sound.
The [README](README.md) has the list of files under "Structure". `docs/reference.md` describes every function.

## Commands

```bash
uv run python -m unittest                                                          # all Python tests, about 7 seconds
uv run python -m unittest tests.test_engine.EngineTest.test_times_and_values       # a single test
node --test tests/vscode/*.test.js                                                 # the VS Code extension
uv run python -c 'from uzupy import *; print(s("bd sn").every(2, rev)(0, 2))'      # events of cycles 0 and 1, silent
UV_PROJECT_ENVIRONMENT=/tmp/uzupy312 uv run --python 3.12 python -m unittest       # the oldest Python, without touching .venv
```

CI runs the tests on Linux, Windows and macOS with Python 3.12 and 3.15. There is no linter, formatter or build step.

## Do not make sound by accident

The first use of a slot (`d1 << ...`), `hush()`, `setcps()` and the like starts the real engine. It sends to SuperDirt on port 57120, which may be running, perhaps in the middle of a performance, and listens on port 6010. `enable_link()` changes the tempo of other apps on the network.

- To look at a pattern, print it or call it with a time span, as above. This makes no sound.
- To test playing, use an `Engine` with a fake output and a fake clock, as in `tests/test_engine.py`. For Link, use `OfflineLink` from `tests/test_link.py`.
- Play real sound only if the user asks for it.

## How it works

- A `Pattern` is a function from a time span to a list of `Hap`s. Times are `Fraction`s in cycles. Convert numbers with `to_time`, and do not let floats into times.
- Arguments that can be patterns go through `_with_arg`, `numbers`, `words` or `bools`. Arguments that are transforms go through `as_transform`, so that `room(0.9)` and `id` work too.
- `@transform` (in `transforms.py`) makes a function a method of `Pattern` and also the form that waits for its pattern, as in `jux(rev)`. The methods written directly in `core/pattern.py` are listed by hand in `transforms.py`.
- `_install_methods` in `controls.py` does the same for controls. A control is added with `_control("name", kind)`.
- `Engine.tick` runs every 50 ms in a thread of its own. An error in one pattern is reported once and must not stop the others. `Engine.play` checks a new pattern first, so that a mistake leaves the old one playing.
- The extension runs `uzupy --stdio` and exchanges one JSON message per line (`live.py` and `vscode/session.js`).

## Behaviour follows Tidal 1.10

If uzupy and Tidal differ, uzupy is wrong, unless the difference is listed under "Where uzupy differs on purpose" in `docs/coming-from-tidal.md`. This includes the values of the random functions.

`tests/golden/tidal.json` holds the results of the real Tidal. Never edit it by hand. Cases are in `tests/golden/cases.py` and `reference.py` as (Tidal code, type, uzupy code). Their results are stored by position, so after any change to the cases, regenerate the file. This makes no sound and needs ghci with the tidal package:

```bash
uv run python -m tests.golden.generate
```

If Tidal is not installed, say so instead of guessing the results.

## Adding a function

1. Write it in the file of its chapter in `src/uzupy/library/`, with a docstring, and add it to `__all__` there. A new file must also be added to `src/uzupy/__init__.py`, in three places.
2. Add cases to `tests/golden/reference.py` and regenerate.
3. Describe it in `docs/reference.md` under a heading `### name`, with an example, and add it to the list of links at the top. The tests check the heading but not the list.
4. Add it to the table in `docs/coming-from-tidal.md`, and to the README if it belongs in the overview.
5. Update the suggestions of the VS Code extension with `uv run python -m tests.suggestions`. They are made from the reference and the code, so also do this after changing a description or an argument. Never edit `suggestions.json` by hand.

`tests/test_docs.py` runs every Python example and table in the documentation. It also checks that `examples/first.py` is the same as in the README.

A new file of the extension must be added to `files` in its `package.json`. Its README and changelog are shown on the Visual Studio Marketplace, so links in them must be complete addresses. Changes to the extension go under "Unreleased" in the changelog, which becomes the version number when the version is raised.

## Conventions

- Everything in the repository is in English: short, plain sentences that a musician can follow. Error messages say what to write instead.
- LinkPython-extern is the only dependency, and the extension has none. The tests use only `unittest` and `node:test`.
- Lines are up to about 120 characters.
- Import Link from `_link`, not from `link`, since a user's own `link.py` would be loaded instead.
- Commit messages have a subject such as "Add the iter transform", and a body that says what changes for the user and how it compares with Tidal.
- The version is in `pyproject.toml`, `src/uzupy/__init__.py`, `src/uzupy/vscode/package.json` and `uv.lock` (`uv lock` updates the last). Raise it in a commit of its own, "Raise the version to x.y.z", and only when asked.

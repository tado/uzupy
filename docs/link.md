# Ableton Link

With [Ableton Link](https://www.ableton.com/en/link/), uzupy plays in time with Ableton Live and many other apps, on the same computer or on others in the same network. It is part of uzupy, so there is nothing else to install.

## Turning it on

```python
enable_link()
```

Then switch on Link in the other app. In Live 12, click the **Link** toggle in the Control Bar at the top. If you do not see it, it is hidden in the Link tab of Live's Settings.

Once they have found each other, the Output panel in VS Code says `Link: connected to 1 other app`. The toggle in Live shows the number of other apps as well.

Link is off when uzupy starts and after "uzupy: Restart", so `enable_link()` is best placed near the top of your file. `disable_link()` turns it off again, and the music goes on alone at the same tempo.

[`examples/ableton_live.py`](../examples/ableton_live.py) is a piece for uzupy and Live together. [Playing Ableton Live](midi.md#playing-ableton-live) shows how to set up Live for it.

## On from the start

To have Link on whenever uzupy starts in a folder, add these two lines at the end of its `pyproject.toml` and run "uzupy: Restart":

```toml
[tool.uzupy]
link = true
```

All apps with Link in the same network share one tempo. If several people use Link in one room, such as in a workshop, everybody changes the tempo of everybody else.

## What is shared

- **The tempo.** When it changes in one app, it changes in all of them. That includes `setcps`, `setbpm` and patterns with `cps`. If you join others who are already connected, their tempo is used. Link allows 20 to 999 beats per minute. For any other tempo, turn it off.
- **The place in the bar.** A cycle has 4 beats unless you [change that](#beats-in-a-cycle), and it starts together with the bars of the other apps. When uzupy joins them, it moves to their place in the bar at once.

Each app starts and stops on its own, and counts its own cycles or bars. While others are connected, `reset_cycles()` and `set_cycle()` keep the place in the bar, so the new cycle starts with the next bar.

```python
setbpm(125)

print(getbpm())
```

## Beats in a cycle

A cycle is as long as a bar in 4/4. For another time signature, set the number of quarter notes in a bar: 3 for 3/4 and 6/8, or 3.5 for 7/8. Add this at the end of the `pyproject.toml` of your folder and run "uzupy: Restart". If there already is a line with `[tool.uzupy]`, put the second line below it.

```toml
[tool.uzupy]
beats_per_cycle = 3
```

Use the same time signature in the other apps, since Link does not share it. In Live, also choose **1 Bar** in the Quantization menu of the Control Bar, since Live keeps that length in step with others.

The setting also counts without Link: `setbpm(120)` is then the same as `setcps(120 / 60 / 3)`. It does not change the tempo that uzupy starts with, which is always 0.5625 cycles per second.

## If it is not quite in time

uzupy sends sounds ahead of time so that they are heard on the beat. The sound hardware can add a short delay that uzupy does not know about. If the others are a little early, play everything earlier by some milliseconds:

```python
all(nudge(-0.01))
```

`all(lambda x: x)` takes that away.

If the apps do not find each other, check that the computers are in the same network and that no firewall is in the way. If macOS asks whether VS Code may find devices on your local network, allow it.

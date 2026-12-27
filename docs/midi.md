# MIDI

uzupy works with MIDI in the same way as Tidal: SuperCollider talks to the devices. Whatever you have set up for Tidal works with uzupy too.

## Playing MIDI devices

Run this in SuperCollider after SuperDirt has started. It adds a sound called `midi` that sends notes to a device. The first line posts the names of your devices, which go into the second.

```supercollider
MIDIClient.init;
~midiOut = MIDIOut.newByName("IAC Driver", "Bus 1");
~midiOut.latency = 0;
~dirt.soundLibrary.addMIDI(\midi, ~midiOut);
```

On a Mac, the IAC Driver connects uzupy to other programs such as Ableton Live. Switch it on in Audio MIDI Setup, under Window > Show MIDI Studio.

Then play it like any other sound:

```python
d1 << note("c5 e5 g5 e5").s("midi").midichan(1)
```

- `midichan` counts from 0, so this is channel 2.
- Start with `note(...)` to play every note. `s("midi").note("c5 e5")` plays one sound per cycle and so only the first note, as with other sounds.
- `gain` sets the velocity and `legato` the length.

Control changes go from 0 to 127. `cc` takes the number and the value together, `ccn` and `ccv` take them one by one:

```python
d2 << s("midi*2").cc("74:100 71:20")

d2 << s("midi*16").ccn(74).ccv(sine.range(0, 127).slow(4))
```

To keep a sequencer or a drum machine in time, send it 24 clock messages per beat, which is 96 for a cycle of 4 beats:

```python
d3 << s("midi*96").midicmd("midiClock")

once << s("midi").midicmd("start")
```

All controls for MIDI are listed in the [reference](reference.md#midi).

## Playing Ableton Live

[`examples/ableton_live.py`](../examples/ableton_live.py) plays four tracks in Live, in time through [Ableton Link](link.md). To set up Live on a Mac:

1. Switch on the IAC Driver and run the code above in SuperCollider.
2. In Live's MIDI settings, turn on **Track** and **Remote** for the input from the IAC Driver.
3. Create four MIDI tracks. For each, set **MIDI From** to the IAC Driver with channel 1, 2, 3 or 4, and **Monitor** to **In**.
4. Put a Drum Rack on the first track, and instruments for a bass, a pad and an arpeggio on the others.

A few things to know:

- Live shows notes two octaves lower. `c5` in uzupy is C3 in Live.
- `gain` works on the velocity as it does on the volume of other sounds: 1 gives 50, 1.15 gives 88, 1.2 gives 105, and from about 1.26 it is 127.
- If Live sounds a little late, send the notes earlier with `nudge`, as in `.nudge(-0.01)`.
- To move a knob in Live with control changes, run only that pattern, for example with `d6.solo()`. Then open the MIDI Map Mode in Live and click the knob.

## Using knobs and keys

Run this in SuperCollider. It passes on what your controllers send, as numbers from 0 to 1.

```supercollider
(
if(MIDIClient.initialized.not) { MIDIClient.init };
MIDIIn.connectAll;
~uzupy = NetAddr("127.0.0.1", 6010);
MIDIdef.cc(\uzupyKnobs, { |value, number| ~uzupy.sendMsg("/ctrl", number.asString, value / 127) }).permanent_(true);
MIDIdef.noteOn(\uzupyKeys, { |velocity, number| ~uzupy.sendMsg("/ctrl", "n" ++ number, velocity / 127) }).permanent_(true);
MIDIdef.noteOff(\uzupyKeysOff, { |velocity, number| ~uzupy.sendMsg("/ctrl", "n" ++ number, 0.0) }).permanent_(true);
)
```

`ctrl_in(23, 0.5)` is the last value of the knob with control number 23, or 0.5 until you turn it. In the mini-notation, `^23` does the same but is silent until then. `^n36` is the velocity of key 36 while it is held.

```python
d1 << s("bd*8").lpf(ctrl_in(23, 0.5).rangex(200, 8000))

d2 << s("hh*8").gain("^n36")
```

- A value is used for the sounds that start after it comes in. It takes about a quarter of a second to hear it, since sounds are sent ahead of time.
- Anything else that can send OSC works as well. Send `/ctrl` with a name and a value to port 6010.
- Tidal listens on the same port, so only one of them can receive values at a time. If a pattern waits for a value that cannot come in, uzupy says so.

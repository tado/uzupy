# Ableton Live plays the notes that come in over MIDI, SuperDirt plays its own sounds,
# and Link keeps both in time. Switch on Link in Live first.
# Run the blocks one at a time, from top to bottom.
from uzupy import *

# This changes the tempo in Live as well.
setbpm(124)

# Sends notes to a MIDI channel, counted from 1 as in Live.
# Live needs a moment to make the sound, so they go out 10 ms early.
def live(notes, channel):
    return notes.s("midi").midichan(channel - 1).nudge(-0.01)

# Channel 1, a Drum Rack: 36 is the kick, 39 the clap and 42 the closed hi-hat.
d1 << live(midinote("36*4").gain(1.2), 1)

d2 << live(midinote("[~ 39]*2, 42*8").gain("[1 1.15]*4").rarely(fast(2)), 1)

# Channel 2, a bass
d3 << live(
    note("<c3 af2 ef3 bf2>(5,16)")
    .sometimes(add(note(12)))
    .legato(0.8)
    .gain(1.15),
    2,
)

# The chords for d4 and d5, one per cycle. Run this block before them.
chords = "<c4'min7 af3'maj7 ef3'maj7'ii bf3'dom7>"

# Channel 3, a pad
d4 << live(note(chords).legato(0.95), 3)

# Channel 4, an arpeggio in sixteenth notes that goes up and down in turn
d5 << live(
    note(chords)
    .struct("t*4")
    .arp("<up down>")
    .often(add(note(12)))
    .gain(rand.range(0.9, 1.15)),
    4,
)

# Control change 74 on channel 2, to move the filter of the bass
d6 << s("midi*32").midichan(1).ccn(74).ccv(sine.slow(4).range(20, 110))

# SuperDirt plays along.
d7 << s("glitch(5,8)").n(irand(8)).room(0.4).size(0.8).pan(rand)

hush()

# Put the cursor inside a block and press Control+Enter to run it.
# To stop, press Control+Alt+H (Control+Option+H on a Mac) or run hush() at the end.
from uzupy import *

setcps(125 / 60 / 4)

d1 << s("bd*4").gain(1.1)

d2 << (
    s("hh*8")
    .gain("1.0 1.3")
    .sometimes_by(0.2, fast(2))
    # .pan(rand)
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
d6 << (
    s("supermandolin*4")
    .note(chords)
    .add(note(12))
    .arp("<up down converge updown>")
    .gain(0.9)
    .room(0.4).size(0.8)
)

d1.silence()

hush()

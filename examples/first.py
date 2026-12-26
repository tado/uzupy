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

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

d4 << (
    s("superpiano(<3 5>,8)")
    .note("<c4 a3 f3 g3>")
    .add(note("[0, 7, 12]"))
    .lpf(sine.slow(4).range(400, 4000))
    .legato(0.8)
    .jux(rev)
)

d5 << (
    s("supersaw(9, 16)")
    .note("c3")
    .add(note(scale("minPent", irand(10))))
    .lpf(sine.slow(4).range(400, 4000)).resonance(0.3)
)

d1.silence()

hush()

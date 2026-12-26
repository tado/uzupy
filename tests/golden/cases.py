"""Tidal expressions and their uzupy equivalents.

MINI strings are given to both as they are. EXPR holds (Tidal expression, type, uzupy expression).
"""

from uzupy import *  # noqa: F403

CYCLES = 8

MINI = [
    "bd", "bd sn", "bd [sn cp]", "bd [sn [cp hh] cp]", "[bd, sn cp]", "bd sn, hh hh hh",
    "~ sn", "bd ~ sn ~", "bd - sn", "bd*2 sn", "bd/2", "bd*1.5 sn", "[bd sn]/1.5", "bd*<2 3>",
    "bd*[2 3]", "[bd sn]*2 cp", "bd! sn", "bd!3 sn", "bd ! sn", "bd! ! sn", "bd@3 sn", "bd _ sn",
    "bd _ _ sn@1.5", "bd@3 _ sn", "<bd sn cp>", "<bd sn>*2", "<bd sn>/2", "<bd [sn cp]> hh",
    "<bd sn, cp hh oh>", "<bd!2 sn>", "<bd@3 sn>", "<bd <sn cp>>", "{bd sn cp}%4", "{bd sn, cp hh oh}",
    "{bd sn cp}%<2 4>", "{bd sn cp}%[2, 3]", "{bd*2 sn cp}%2", "bd(3,8)", "bd(3,8,2)", "bd(5,8) sn",
    "bd(<3 5>,8)", "bd(3,8,<0 2>)", "bd(-3,8)", "bd([3,5],8)", "[bd sn](3,8)", "<bd sn>(3,8,1)",
    "bd(3,8)?", "bd:3 sn:1", "bd . sn sn . hh hh hh", "bd sn . cp", "bd? sn", "bd*8?", "bd*8?0.3",
    "bd*4? sn*4?", "[bd sn cp hh]?", "bd? | sn", "bd | sn | cp", "[bd | sn | cp]*4", "bd [sn | cp]? hh*3?",
    "808 909:2", "bd.x sn_y", "",
]
NUMBERS = [
    "1 2 3", "0 .. 3", "3 .. 0", "0 .. <2 4>", "{0 .. 6}%4", "1 -2 0.5", "-1.5", "[1 2]*2", "0*4 7", "1? 2? 3? 4?",
]
NOTES = ["c e g", "c4 e4 g4", "cs3 ef6 b", "c5 a", "0 c3 12"]

_b = lambda: s("bd sn [cp hh]")  # noqa: E731
_B = '(s "bd sn [cp hh]")'
EXPR = [
    (f"fast 2 {_B}", "C", lambda: _b().fast(2)),
    (f"fast 1.5 {_B}", "C", lambda: _b().fast(1.5)),
    (f'fast "<2 3>" {_B}', "C", lambda: _b().fast("<2 3>")),
    (f'fast "2 [3 4]" {_B}', "C", lambda: _b().fast("2 [3 4]")),
    (f"slow 3 {_B}", "C", lambda: _b().slow(3)),
    (f'slow "<1 2>" {_B}', "C", lambda: _b().slow("<1 2>")),
    (f"0.25 ~> {_B}", "C", lambda: _b().late(0.25)),
    (f"(1/3) <~ {_B}", "C", lambda: _b().early(1 / 3)),
    (f'"<0 0.25>" <~ {_B}', "C", lambda: _b().early("<0 0.25>")),
    (f"rev {_B}", "C", lambda: _b().rev()),
    ('rev $ s "<bd sn>/2"', "C", lambda: s("<bd sn>/2").rev()),
    (f"every 3 rev {_B}", "C", lambda: _b().every(3, rev)),
    (f'every "<2 3>" (fast 2) {_B}', "C", lambda: _b().every("<2 3>", fast(2))),
    (f"every 3 (rev . fast 2) {_B}", "C", lambda: _b().every(3, fast(2).rev())),
    (f"every 0 rev {_B}", "C", lambda: _b().every(0, rev)),
    (f"every 2 (# room 0.9) $ {_B} # room 0.1", "C", lambda: _b().room(0.1).every(2, room(0.9))),
    (f"off 0.125 (# crush 4) {_B}", "C", lambda: _b().off(0.125, crush(4))),
    (f'off 0.25 (|+ note 12) $ {_B} # note "0 7"', "C", lambda: _b().note("0 7").off(0.25, add(note(12)))),
    (f'off "<0.25 0.125>" rev {_B}', "C", lambda: _b().off("<0.25 0.125>", rev)),
    (f"superimpose (fast 2) {_B}", "C", lambda: _b().superimpose(fast(2))),
    (f"jux rev {_B}", "C", lambda: _b().jux(rev)),
    (f"jux (rev . fast 2) {_B}", "C", lambda: _b().jux(fast(2).rev())),
    (f"jux rev $ {_B} # pan 0.3", "C", lambda: _b().pan(0.3).jux(rev)),
    (f"every 3 (jux rev) {_B}", "C", lambda: _b().every(3, jux(rev))),
    ('degradeBy 0.3 $ s "hh*16"', "C", lambda: s("hh*16").degrade_by(0.3)),
    ('degradeBy "<0.2 0.8>" $ s "hh*16"', "C", lambda: s("hh*16").degrade_by("<0.2 0.8>")),
    ('sometimesBy 0.2 (fast 2) $ s "hh*8"', "C", lambda: s("hh*8").sometimes_by(0.2, fast(2))),
    ('sometimesBy "<0.2 0.7>" (# speed 2) $ s "hh*8"', "C", lambda: s("hh*8").sometimes_by("<0.2 0.7>", speed(2))),
    ('sometimes (# speed 2) $ s "hh*8"', "C", lambda: s("hh*8").sometimes(speed(2))),
    ('jux rev $ sometimesBy 0.2 (fast 2) $ s "bd*2 [sn cp]"', "C",
     lambda: s("bd*2 [sn cp]").sometimes_by(0.2, fast(2)).jux(rev)),
    (f"{_B} # room 0.5 # delay 0.8", "C", lambda: _b().room(0.5).delay(0.8)),
    (f'{_B} # room "<0.2 0.8> 0.4"', "C", lambda: _b().room("<0.2 0.8> 0.4")),
    (f'{_B} # s "x y"', "C", lambda: _b().s("x y")),
    ('n "0 1" # s "bd"', "C", lambda: n("0 1").s("bd")),
    ('s "bd:3 sn" # n 1', "C", lambda: s("bd:3 sn").n(1)),
    (f'{_B} # gain 1 |* gain "0.5 0.25"', "C", lambda: _b().gain(1).mul(gain("0.5 0.25"))),
    (f'{_B} # note "0 7" |+ note "[0, -12]"', "C", lambda: _b().note("0 7").add(note("[0, -12]"))),
    (f'{_B} # note "c3" |- note "<0 5>/2"', "C", lambda: _b().note("c3").sub(note("<0 5>/2"))),
    (f'{_B} # note 5 |+| note "0 1 2 3"', "C", lambda: _b().note(5).add(note("0 1 2 3"), how="both")),
    (f'{_B} # note 5 +| note "0 1 2 3"', "C", lambda: _b().note(5).add(note("0 1 2 3"), how="right")),
    (f'{_B} # speed 2 |/ speed "4 8"', "C", lambda: _b().speed(2).div(speed("4 8"))),
    (f"{_B} # lpf (range 400 8000 sine)", "C", lambda: _b().lpf(sine.range(400, 8000))),
    (f"{_B} # lpf (range 400 8000 $ slow 4 saw)", "C", lambda: _b().lpf(saw.slow(4).range(400, 8000))),
    ('s "hh*8" # pan rand', "C", lambda: s("hh*8").pan(rand)),
    ('s "hh*8" # n (irand 5)', "C", lambda: s("hh*8").n(irand(5))),
    ('s "hh*8" # pan (range "<0 0.5>" 1 rand)', "C", lambda: s("hh*8").pan(rand.range("<0 0.5>", 1))),
    (f'{_B} # pF "myparam" 0.3', "C", lambda: _b().ctrl(myparam=0.3)),
    ('s "bd*2" # up "0 12" # legato 0.5 # hpf 200 # vowel "a e"', "C",
     lambda: s("bd*2").up("0 12").legato(0.5).hpf(200).vowel("a e")),
    ('"1 2 3" + "10 20"', "D", lambda: mini("1 2 3").add("10 20", how="both")),
    ('"1 2 3" |+ "10 20"', "D", lambda: mini("1 2 3") + "10 20"),
    ("segment 4 (range 1 5 saw)", "D", lambda: saw.range(1, 5).segment(4)),
    ("segment 4 tri", "D", lambda: tri.segment(4)),
    ("segment 4 square", "D", lambda: square.segment(4)),
    ("segment 4 (cosine + isaw)", "D", lambda: (cosine + isaw).segment(4)),
    ("segment 5 (slow 3 rand)", "D", lambda: rand.slow(3).segment(5)),
    ('cat ["1 2", "3", "4*3"]', "D", lambda: cat("1 2", 3, "4*3")),
    ('fastcat ["1 2", "3", "<4 5>"]', "D", lambda: seq("1 2", 3, "<4 5>")),
    ('stack ["1 2", "3"]', "D", lambda: stack("1 2", 3)),
    ('timecat [(3, "1*4"), (1, "2*2")]', "D", lambda: timecat((3, "1*4"), (1, "2*2"))),
]

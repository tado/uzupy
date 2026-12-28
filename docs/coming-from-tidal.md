# Coming from Tidal

This follows the chapters of [Tidal's reference](https://tidalcycles.org/docs/reference/cycles), with the code for Tidal on the left and for uzupy on the right.
The [uzupy reference](reference.md) describes what each function does.
A dot at the start means that it is chained to a pattern, as in `s("bd sn").ply(2)`. Every transform also works on its own, as in `jux(ply(2))` or `ply(2)(s("bd sn"))`.

- Names are written with `_` instead of capital letters: `fastGap` is `fast_gap`.
- Most numbers can be patterns: `.ply("<2 3>")`.
- Where Tidal takes a list of values or transforms, give them one by one: `.layer(rev, fast(2))`.
- `iter`, `slice`, `ascii` and `all` have the same names as functions of Python, which they hide after `from uzupy import *`. `all` still works as Python's own with a list, as in `all(x > 0 for x in numbers)`. For the others write `import builtins` and `builtins.iter(...)`.

## Concatenation

| Tidal | uzupy |
|---|---|
| `cat [s "bd*2", s "hh*3"]` | `cat(s("bd*2"), s("hh*3"))` |
| `fastcat [s "bd*2", s "hh*3"]` | `seq(s("bd*2"), s("hh*3"))` or `fastcat(s("bd*2"), s("hh*3"))` |
| `timeCat [(1, s "bd*4"), (2, s "hh*8")]` | `timecat((1, s("bd*4")), (2, s("hh*8")))` |
| `randcat [s "bd*2", s "hh*3"]` | `randcat(s("bd*2"), s("hh*3"))` |
| `wrandcat [(s "bd*2", 5), (s "hh*3", 1)]` | `wrandcat((s("bd*2"), 5), (s("hh*3"), 1))` |
| `append (s "bd*2") (s "hh*3")` | `s("bd*2").append(s("hh*3"))` |
| `fastAppend (s "bd*2") (s "hh*3")` | `s("bd*2").fast_append(s("hh*3"))` |
| `wedge (1/4) (s "bd*2") (s "hh*3")` | `wedge(1/4, s("bd*2"), s("hh*3"))` |
| `brak $ ...` | `.brak()` |
| `listToPat [0, 4, 7]` / `fromList [0, 4, 7]` | `seq(0, 4, 7)` / `cat(0, 4, 7)` |
| `fromMaybes [Just 0, Nothing, Just 2]` | `seq(0, silence, 2)` |
| `flatpat $ listToPat [[0,4,7],[5,9]]` | `flatpat(seq(pure([0, 4, 7]), pure([5, 9])))` |
| `run 4` / `scan 4` | `run(4)` / `scan(4)` |

## Accumulation

| Tidal | uzupy |
|---|---|
| `overlay (s "bd") (s "hh*4")` / `stack [s "bd", s "hh*4"]` | `overlay(s("bd"), s("hh*4"))` / `stack(s("bd"), s("hh*4"))` |
| `superimpose (fast 2) $ ...` | `.superimpose(fast(2))` |
| `layer [rev, fast 2] $ ...` | `.layer(rev, fast(2))` |
| `s $ steps [("cp","x  x"),("bd","xxxx")]` | `s(steps({"cp": "x  x", "bd": "xxxx"}))` |
| `iter 4 $ ...` / `iter' 4 $ ...` | `.iter(4)` / `.iter_back(4)` |

## Alteration

| Tidal | uzupy |
|---|---|
| `range 1 5 sine` / `rangex 20 2000 sine` | `sine.range(1, 5)` / `sine.rangex(20, 2000)` |
| `quantise 5 sine` | `sine.quantise(5)` |
| `degrade $ ...` / `degradeBy 0.9 $ ...` / `unDegradeBy 0.9 $ ...` | `.degrade()` / `.degrade_by(0.9)` / `.undegrade_by(0.9)` |
| `ply "2 3" $ ...` | `.ply("2 3")` |
| `plyWith 3 (\|* gain 0.8) $ ...` | `.ply_with(3, mul(gain(0.8)))` |
| `spaceOut [1, 0.5] $ ...` | `.space_out(1, 0.5)` |
| `stutter 4 (1/16) $ ...` | `.stutter(4, 1/16)` |
| `stripe 2 $ ...` / `slowstripe 2 $ ...` | `.stripe(2)` / `.slowstripe(2)` |
| `palindrome $ ...` | `.palindrome()` |
| `snowball 3 (overlay) (fast 2) $ ...` | `.snowball(3, overlay, fast(2))` |
| `soak 4 (hurry 2) $ ...` | `.soak(4, hurry(2))` |
| `trunc 0.75 $ ...` / `linger 0.25 $ ...` | `.trunc(0.75)` / `.linger(0.25)` |
| `chunk 4 (hurry 2) $ ...` / `chunk' 4 (hurry 2) $ ...` | `.chunk(4, hurry(2))` / `.chunk_back(4, hurry(2))` |
| `loopFirst $ ...` / `timeLoop 2 $ ...` | `.loop_first()` / `.time_loop(2)` |
| `bite 4 "0 2*2" $ ...` | `.bite(4, "0 2*2")` |
| `ribbon 10 2 $ ...` or `rib 10 2 $ ...` | `.ribbon(10, 2)` or `.rib(10, 2)` |
| `s $ permstep 8 ["bd","sn"] "0 0.5"` | `s(permstep(8, ["bd", "sn"], "0 0.5"))` |
| `shuffle 4 $ ...` / `scramble 4 $ ...` | `.shuffle(4)` / `.scramble(4)` |
| `rot "<1 2>" $ ...` | `.rot("<1 2>")` |
| `s (step "sn" "x x 12 ")` | `s(step("sn", "x x 12 "))` |
| `s (step' ["bd","sn"] "0 1 01")` | `s(step(["bd", "sn"], "0 1 01"))` |
| `lindenmayer 5 "0:1~,1:01" "0"` | `lindenmayer(5, "0:1~,1:01", "0")` |
| `spread fast [1, 2] $ ...` / `fastspread fast [1, 2] $ ...` | `.spread(fast, 1, 2)` / `.fastspread(fast, 1, 2)` |
| `spreadf [rev, fast 2] $ ...` or `spread ($) [rev, fast 2] $ ...` | `.spreadf(rev, fast(2))` |
| `spreadChoose fast [1, 2, 3] $ ...` | `.spread_choose(fast, 1, 2, 3)` |
| `every 4 (const $ s "hh*8") $ ...` | `.every(4, const(s("hh*8")))` |

## Performance

| Tidal | uzupy |
|---|---|
| `resetCycles` / `setCycle 8` | `reset_cycles()` / `set_cycle(8)` |
| `getnow` | `getnow()` |
| `setcps 0.6` / `setbpm 125` | `setcps(0.6)` / `setbpm(125)` |
| `getcps` / `getbpm` | `getcps()` / `getbpm()` |
| `enableLink` / `disableLink` | `enable_link()` / `disable_link()` |
| `enableLink` in `BootTidal.hs` | [`link = true` in `pyproject.toml`](link.md#on-from-the-start) |
| `cBeatsPerCycle = 3, cQuantum = 3` in `BootTidal.hs` | [`beats_per_cycle = 3` in `pyproject.toml`](link.md#beats-in-a-cycle) |
| `d1 $ trigger $ s "bd sn"` | `d1 << s("bd sn").trigger()` |
| `d1 $ qtrigger $ s "bd sn"` or `d1 $ qt $ s "bd sn"` | `d1 << s("bd sn").qtrigger()` or `d1 << s("bd sn").qt()` |
| `d1 $ mtrigger 4 $ s "bd sn"` or `d1 $ mt 4 $ s "bd sn"` | `d1 << s("bd sn").mtrigger(4)` or `d1 << s("bd sn").mt(4)` |
| `d1 $ rtrigger $ s "bd sn"` / `d1 $ ftrigger $ s "bd sn"` | `d1 << s("bd sn").rtrigger()` / `d1 << s("bd sn").ftrigger()` |
| `d1 $ triggerWith ((/4) . fromIntegral . ceiling . (*4)) $ s "bd"` | `d1 << s("bd").trigger_with(lambda t: round(t * 4) / 4)` |
| `d1 $ qtrigger $ filterWhen (>=0) $ s "bd sn"` | `d1 << s("bd sn").filter_when(lambda t: t >= 0).qtrigger()` |
| `all $ hurry 2`, and `all id` to end it | `all(hurry(2))`, and `all(id)` to end it |
| `once $ s "bd"` | `once << s("bd")` |
| `asap $ s "bd"` | `asap << s("bd")` |
| `mute 1` / `unmute 1` / `unmuteAll` | `d1.mute()` / `d1.unmute()` / `unmute_all()` |
| `solo 1` / `unsolo 1` / `unsoloAll` | `d1.solo()` / `d1.unsolo()` / `unsolo_all()` |

## Conditions

| Tidal | uzupy |
|---|---|
| `every 3 (fast 2) $ ...` / `every' 3 1 (fast 2) $ ...` | `.every(3, fast(2))` / `.every(3, fast(2), offset=1)` |
| `foldEvery [5, 3] (fast 2) $ ...` | `.fold_every([5, 3], fast(2))` |
| ``when ((> 1) . (`mod` 4)) rev $ ...`` | `.when(lambda cycle: cycle % 4 > 1, rev)` |
| `whenT ((< 0.5) . cyclePos) (hurry 2) $ ...` | `.when_t(lambda t: t % 1 < 0.5, hurry(2))` |
| `whenmod 8 6 rev $ ...` | `.whenmod(8, 6, rev)` |
| ``ifp ((== 0) . (`mod` 2)) (striate 4) rev $ ...`` | `.ifp(lambda cycle: cycle % 2 == 0, striate(4), rev)` |
| `while "1 0" (fast 2) $ ...` | `.while_("1 0", fast(2))` |
| `fix (hurry 2) (s "drum" # n "1") $ ...` | `.fix(hurry(2), s("drum").n(1))` |
| `unfix (hurry 2) (n "1") $ ...` | `.unfix(hurry(2), n(1))` |
| `contrast (# crush 4) (# speed 2) (n "1") $ ...` | `.contrast(crush(4), speed(2), n(1))` |
| `contrastBy (>=) (# crush 4) (# speed 2) (n "2") $ ...` | `.contrast_by(lambda test, value: test >= value, crush(4), speed(2), n(2))` |
| `fixRange (# crush 4) (pure $ Map.singleton "n" (VN 3, VN 5)) $ ...` | `.fix_range(crush(4), {"n": (3, 5)})` |
| `unfixRange (# crush 4) (pure $ Map.singleton "n" (VN 3, VN 5)) $ ...` | `.unfix_range(crush(4), {"n": (3, 5)})` |
| `contrastRange (# crush 4) (# speed 2) (pure $ Map.singleton "n" (VN 3, VN 5)) $ ...` | `.contrast_range(crush(4), speed(2), {"n": (3, 5)})` |
| `chooseBy "0 0.5" ["bd","sn"]` / `wchooseBy "0 0.5" [("bd",1),("sn",3)]` | `choose_by("0 0.5", "bd", "sn")` / `wchoose_by("0 0.5", ("bd", 1), ("sn", 3))` |
| `select "<0 0.5 1>" [s "bd", s "sn", s "hh"]` | `select("<0 0.5 1>", s("bd"), s("sn"), s("hh"))` |
| `selectF "<0 0.5>" [rev, hurry 2] $ ...` | `.select_f("<0 0.5>", rev, hurry(2))` |
| `pickF "<0 1>" [rev, hurry 2] $ ...` | `.pick_f("<0 1>", rev, hurry(2))` |
| `squeeze "0 1*2" [s "bd sn", s "hh*3"]` | `squeeze("0 1*2", s("bd sn"), s("hh*3"))` |
| `inhabit [("a", s "bd*2"), ("b", s "sn")] "a b"` | `inhabit({"a": s("bd*2"), "b": s("sn")}, "a b")` |
| `struct (binary "<22 23>") $ ...` / `struct (binaryN 4 5) $ ...` | `.struct(binary("<22 23>"))` / `.struct(binary_n(4, 5))` |
| `struct (ascii "abc") $ ...` / `struct (necklace 12 [4, 2]) $ ...` | `.struct(ascii("abc"))` / `.struct(necklace(12, 4, 2))` |
| `struct (inv "t f") $ ...` | `.struct(inv("t f"))` |
| `substruct "t t*2" $ ...` / `mask "1 0 1 1" $ ...` | `.substruct("t t*2")` / `.mask("1 0 1 1")` |
| `sew "t f" (n "0*4") (n "1*8")` | `sew("t f", n("0*4"), n("1*8"))` |
| `stitch "t f t t" (s "bd") (s "sn")` | `stitch("t f t t", s("bd"), s("sn"))` |
| `euclid 3 8 $ ...` / `euclidInv 3 8 $ ...` | `.euclid(3, 8)` / `.euclid_inv(3, 8)` |
| `euclidFull 3 8 (s "bd") (s "hh")` | `s("bd").euclid_full(3, 8, s("hh"))` |
| `beat "0,7,10" 16 $ ...` | `.beat("0,7,10", 16)` |
| `reset "1 0 1" $ ...` / `restart "1 0 1" $ ...` | `.reset("1 0 1")` / `.restart("1 0 1")` |
| `resetTo "0 0.25" $ ...` / `restartTo "0 <1 2>" $ ...` | `.reset_to("0 0.25")` / `.restart_to("0 <1 2>")` |
| `into "1 0" (hurry 2) $ ...` / `chunkInto 4 (hurry 2) $ ...` | `.into("1 0", hurry(2))` / `.chunk_into(4, hurry(2))` |
| `s (fit 1 ["bd","sn","cp"] "0 1")` | `s(fit(1, ["bd", "sn", "cp"], "0 1"))` |

## Time

| Tidal | uzupy |
|---|---|
| `fast 2 $ ...` / `slow 2 $ ...` or `sparsity 2 $ ...` | `.fast(2)` / `.slow(2)` |
| `fastGap 2 $ ...` / `hurry 2 $ ...` | `.fast_gap(2)` / `.hurry(2)` |
| `fastSqueeze "1 2" $ ...` / `slowSqueeze "1 2" $ ...` | `.fast_squeeze("1 2")` / `.slow_squeeze("1 2")` |
| `compress (0.25, 0.75) $ ...` / `zoom (0.25, 0.75) $ ...` | `.compress(0.25, 0.75)` / `.zoom(0.25, 0.75)` |
| `within (0, 0.5) (fast 2) $ ...` | `.within(0, 0.5, fast(2))` |
| `stretch $ ...` | `.stretch()` |
| `playFor 0 4 $ ...` / `revv $ ...` | `.play_for(0, 4)` / `.revv()` |
| `0.25 <~ (s "bd sn")` or `rotL 0.25 $ s "bd sn"` | `s("bd sn").early(0.25)` |
| `0.25 ~> (s "bd sn")` or `rotR 0.25 $ s "bd sn"` | `s("bd sn").late(0.25)` |
| `off "e" (# crush 4) $ ...` / `off (3/16) id $ ...` | `.off("e", crush(4))` / `.off(3/16, id)` |
| `press $ ...` / `pressBy "<0 0.25>" $ ...` | `.press()` / `.press_by("<0 0.25>")` |
| `spin 4 $ ...` | `.spin(4)` |
| `weave 16 (pan sine) [s "bd sn", s "casio*2"]` | `weave(16, pan(sine), s("bd sn"), s("casio*2"))` |
| `weaveWith 3 (s "bd*4") [fast 2, chop 4]` | `weave_with(3, s("bd*4"), fast(2), chop(4))` |
| `tabby 8 (s "bd*8") (s "hh*8")` | `tabby(8, s("bd*8"), s("hh*8"))` |
| `stackwith (pan sine) [s "bd*4", s "hh*8"]` | `stackwith(pan(sine), s("bd*4"), s("hh*8"))` |
| `interlace (s "bd*4") (s "hh*3")` | `interlace(s("bd*4"), s("hh*3"))` |
| `rolled $ n "[0,4,7]"` / `rolledBy "<1 -0.25>" $ n "[0,4,7]"` | `n("[0,4,7]").rolled()` / `n("[0,4,7]").rolled_by("<1 -0.25>")` |
| `rolledWith (1/8) $ n "[0,4,7]"` | `n("[0,4,7]").rolled_with(1/8)` |
| `jux rev $ ...` / `juxBy 0.25 rev $ ...` | `.jux(rev)` / `.jux_by(0.25, rev)` |
| `jux4 rev $ ...` / `juxcut rev $ ...` | `.jux4(rev)` / `.juxcut(rev)` |
| `swingBy (1/3) 4 $ ...` / `swing 4 $ ...` | `.swing_by(1/3, 4)` / `.swing(4)` |
| `ghost $ ...` / `ghost' 0.0625 $ ...` | `.ghost()` / `.ghost_by(0.0625)` |
| `ghostWith (1/16) (\|* gain 0.8) $ ...` | `.ghost_with(1/16, mul(gain(0.8)))` |
| `inside 2 rev $ ...` / `outside 4 rev $ ...` | `.inside(2, rev)` / `.outside(4, rev)` |
| `echo 4 0.2 0.5 $ ...` / `echoWith 4 (1/8) (\|* speed 2) $ ...` | `.echo(4, 0.2, 0.5)` / `.echo_with(4, 1/8, mul(speed(2)))` |

`stut` and `stutWith` are the old names of `echo` and `echoWith`, and are left out.

**Lengths**: where a number is expected, a string can hold `w` (a whole cycle), `h` (half), `q` (quarter), `e` (eighth), `s` (sixteenth), `t` (third), `f` (fifth) and `x` (sixth), also with a number in front:
`.off("e", crush(4))`, `.delaytime("[q 3e]")`. In `n` and `note`, `e` and `f` are still the names of notes.

## Harmony and melody

| Tidal | uzupy |
|---|---|
| `n (scale "major" "0 .. 7")` | `n(scale("major", "0 .. 7"))` |
| `scaleList` / `scaleTable` | `scale_list` / `scale_table` |
| `getScale (scaleTable ++ [("techno", [0,2,3,5])]) "techno" "0 .. 7"` | `get_scale({"techno": [0, 2, 3, 5]})("techno", "0 .. 7")` |
| `toScale [0,2,7] "0 1 2 3"` | `to_scale([0, 2, 7], "0 1 2 3")` |
| `n (scaleWith "major" (raiseDegree 3) "0 .. 7")` | `n(scale_with("major", raise_degree(3), "0 .. 7"))` |
| `n (scaleWith "major" (lowerDegree 2) "0 .. 7")` | `n(scale_with("major", lower_degree(2), "0 .. 7"))` |
| `chordList` / `chordTable` | `chord_list` / `chord_table` |
| `arp "<up down>" $ n "c'maj e'min"` | `n("c'maj e'min").arp("<up down>")` |
| `arpeggiate $ n "c'maj"` or `arpg $ n "c'maj"` | `n("c'maj").arpeggiate()` or `n("c'maj").arpg()` |
| `arpWith reverse $ n "c'maj e'min"` | `n("c'maj e'min").arp_with(lambda notes: notes[::-1])` |
| `n (chromaticiseBy "1 -2" "0 4")` | `n(chromaticise_by("1 -2")("0 4"))` |
| `# metatune 1` | `.metatune(1)` |

## Samplers and sampling

| Tidal | uzupy |
|---|---|
| `# amp 0.5 # accelerate 1 # speed 2 # unit "c"` | `.amp(0.5).accelerate(1).speed(2).unit("c")` |
| `# timescale 2 # timescalewin 4` | `.timescale(2).timescalewin(4)` |
| `chop 4 $ ...` / `striate 4 $ ...` / `striateBy 32 (1/16) $ ...` | `.chop(4)` / `.striate(4)` / `.striate_by(32, 1/16)` |
| `slice 8 "0 2" $ ...` / `splice 8 "0 2" $ ...` | `.slice(8, "0 2")` / `.splice(8, "0 2")` |
| `randslice 32 $ ...` | `.randslice(32)` |
| `# grain 0.2 0.3` / `# grain' "0.2:0.3"` | `.grain(0.2, 0.3)` / `.grain("0.2:0.3")` |
| `chew 4 "0 1 [2 1]" $ ...` | `.chew(4, "0 1 [2 1]")` |
| `splat 4 (s "hh*2") $ ...` | `.splat(4, s("hh*2"))` |
| `loopAt 2 $ chop 4 $ s "breaks125"` | `s("breaks125").chop(4).loop_at(2)` |
| `smash 3 [2, 3, 4] $ ...` / `smash' 3 [2, 3, 4] $ ...` | `.smash(3, 2, 3, 4)` / `.smash(3, 2, 3, 4, chop=True)` |
| `segment 4 saw` or `discretise 4 saw` | `saw.segment(4)` |
| `sig fromRational` | `signal(float)` |
| `envL` / `envLR` / `envEq` / `envEqR` | `env_l` / `env_lr` / `env_eq` / `env_eq_r` |

## Randomness

| Tidal | uzupy |
|---|---|
| `rand` / `irand 8` / `randrun 8` | `rand` / `irand(8)` / `randrun(8)` |
| `normal` / `randStruct 8` | `normal` / `rand_struct(8)` |
| `perlin` / `perlinWith (saw * 4)` | `perlin` / `perlin_with(saw * 4)` |
| `perlin2 (sine * 4)` / `perlin2With (cosine * 2) (sine * 2)` | `perlin2(sine * 4)` / `perlin2_with(cosine * 2, sine * 2)` |
| `sometimesBy 0.3 (# speed 2) $ ...` | `.sometimes_by(0.3, speed(2))` |
| `degradeOverBy 4 0.5 $ ...` | `.degrade_over_by(4, 0.5)` |
| `always` `almostAlways` `often` `sometimes` `rarely` `almostNever` `never` | `always` `almost_always` `often` `sometimes` `rarely` `almost_never` `never` |
| `someCycles (# speed 2) $ ...` / `someCyclesBy 0.3 (# speed 2) $ ...` | `.some_cycles(speed(2))` / `.some_cycles_by(0.3, speed(2))` |
| `segment 8 $ choose [0,2,7]` / `cycleChoose [0,2,7]` | `choose(0, 2, 7).segment(8)` / `cycle_choose(0, 2, 7)` |
| `segment 8 $ wchoose [(0,3),(7,1)]` | `wchoose((0, 3), (7, 1)).segment(8)` |
| `markovPat 8 1 [[0, 1], [0.5, 0.5]]` | `markov_pat(8, 1, [[0, 1], [0.5, 0.5]])` |

## Composition

```python
# Tidal: ur 8 "a b:fx" [("a", s "bd*4"), ("b", s "hh*8")] [("fx", hurry 2)]
d1 << ur(8, "a b:fx", {"a": s("bd*4"), "b": s("hh*8")}, {"fx": hurry(2)})

# Tidal: seqP [(0, 12, s "bd*4"), (4, 8, s "hh*8")]
d1 << seq_p((0, 12, s("bd*4")), (4, 8, s("hh*8")))
reset_cycles()

# Tidal: qtrigger $ seqPLoop [(0, 12, s "bd*4"), (4, 8, s "hh*8")]
d1 << seq_p_loop((0, 12, s("bd*4")), (4, 8, s("hh*8"))).qtrigger()
```

## Control busses

Most values are fixed when a sound starts. Through a control bus they can change while it is playing.
The names end in `bus` and `recv`, and the first argument is the number of the bus:

```python
# Tidal: d1 $ s "superpwm/2" # note "c3" # legato 1 # lpfbus 1 (segment 64 $ range 200 4000 sine)
d1 << s("superpwm/2").note("c3").legato(1).lpfbus(1, sine.range(200, 4000).segment(64))

# Another sound takes its filter from the same bus
d2 << s("supersaw/2").note("g3").legato(1).lpfrecv(1)
```

As in Tidal, this is not possible for controls that SuperDirt needs before the sound starts, such as `n`, `note`, `speed`, `gain` and `legato`.

## mi-UGens

All of the parameters for the Mutable Instruments synths and effects are there, together with `lpg`, `verb`, `clouds`, `cloudsblend`, `rings` and `ripples`, which set several at once:

```python
# Tidal: d1 $ s "plaits*4" # note "c3" # engine "<0 3 7>" # timbre 0.4 # verb 0.5 0.7 0.5 0.1
d1 << s("plaits*4").note("c3").engine("<0 3 7>").timbre(0.4).verb(0.5, 0.7, 0.5, 0.1)
```

They only sound if the UGens and their synths are [installed in SuperCollider](https://tidalcycles.org/docs/reference/mi-ugens-installation).
`engine` only exists as `.engine(...)` and `ctrl(engine=...)`, because `uzupy.engine` is a module.

## MIDI

The setup is the same as for Tidal, as described in [MIDI](midi.md).

| Tidal | uzupy |
|---|---|
| `note "c5 e5" # s "midi" # midichan 1` | `note("c5 e5").s("midi").midichan(1)` |
| `# cc "74:100"` / `# ccn 74 # ccv 100` | `.cc("74:100")` / `.ccn(74).ccv(100)` |
| `# nrpn "300:5"` / `# nrpnn 300 # nrpnv 5` | `.nrpn("300:5")` / `.nrpnn(300).nrpnv(5)` |
| `# progNum 3` / `# polyTouch 50` | `.prog_num(3)` / `.poly_touch(50)` |
| `# midicmd "midiClock"` | `.midicmd("midiClock")` |
| `# lpf (range 200 4000 $ cF 0.5 "23")` | `.lpf(ctrl_in(23, 0.5).range(200, 4000))` |
| `# gain "^23"` | `.gain("^23")` |

`ctrl_in` stands for all of `cF`, `cI`, `cN`, `cS` and so on.

## Transitions

| Tidal | uzupy |
|---|---|
| `xfade 1 $ s "hh*8"` / `xfadeIn 1 8 $ s "hh*8"` | `xfade(1) << s("hh*8")` / `xfade_in(1, 8) << s("hh*8")` |
| `clutch 1 $ s "hh*8"` / `clutchIn 1 8 $ s "hh*8"` | `clutch(1) << s("hh*8")` / `clutch_in(1, 8) << s("hh*8")` |
| `interpolate 1 $ s "hh*8"` / `interpolateIn 1 8 $ s "hh*8"` | `interpolate(1) << s("hh*8")` / `interpolate_in(1, 8) << s("hh*8")` |
| `anticipate 1 $ s "hh*8"` / `anticipateIn 1 4 $ s "hh*8"` | `anticipate(1) << s("hh*8")` / `anticipate_in(1, 4) << s("hh*8")` |
| `jump 1 $ s "hh*8"` / `jumpIn 1 2 $ s "hh*8"` | `jump(1) << s("hh*8")` / `jump_in(1, 2) << s("hh*8")` |
| `jumpIn' 1 2 $ s "hh*8"` / `jumpMod 1 4 $ s "hh*8"` | `jump_in(1, 2, aligned=True) << s("hh*8")` / `jump_mod(1, 4) << s("hh*8")` |
| `wait 1 2 $ s "hh*8"` / `t1 (waitT (xfadeIn 8) 4) $ s "hh*8"` | `wait(1, 2) << s("hh*8")` / `wait_t(xfade_in(1, 8), 4) << s("hh*8")` |
| `mortal 1 4 2 $ s "hh*8"` | `mortal(1, 4, 2) << s("hh*8")` |
| `t1 (wash (fast 2) (# coarse 4) 1 2 3) $ s "hh*8"` | `wash(1, fast(2), coarse(4), 1, 2, 3) << s("hh*8")` |
| `fadeOut 4 $ ...` / `fadeOutFrom 8 4 $ ...` | `.fade_out(4)` / `.fade_out_from(8, 4)` |
| `fadeIn 4 $ ...` / `fadeInFrom 8 4 $ ...` | `.fade_in(4)` / `.fade_in_from(8, 4)` |
| `washIn 1 (fast 2) 4 $ s "hh*8"` / `histpan 1 4 $ s "hh*8"` | `wash_in(1, fast(2), 4) << s("hh*8")` / `histpan(1, 4) << s("hh*8")` |

## Where uzupy differs on purpose

The results are compared with those of the real Tidal in `tests/golden`. These few cases are different:

- `gap` plays sample 0 if `n` is not set, where Tidal plays sample 1.
- `fix` and the like treat `"drum:1"` the same as `s("drum").n(1)`. In Tidal only one of the two matches.
- `every` with an offset leaves events that are longer than a cycle as they are. Tidal's `every'` starts them again each cycle.
- `zoom` also works past the end of the cycle, as in `.zoom(0.75, 1.25)`. In Tidal some of those events come at the wrong time.
- `chew` keeps the rest of an event that is cut in two, as `bite` does. In Tidal it is silent.
- `rolled` strums all notes with the same time, also those in `n("0 1, 4 5")`. Tidal leaves these as they are.
- `arp` and `rolled` only take notes for a chord that sound together. If the value of a control changes during a note, Tidal can take the two values for two notes of a chord.
- `ur` and `inhabit` report a name that does not exist. In Tidal it is silent.
- `d1.solo()` reports an error if `d1` has not played anything yet. Tidal ignores it without a message.
- With [Ableton Link](link.md), `reset_cycles()` and `set_cycle()` play the end of the cycle before until the new one starts with the next bar. In Tidal it is silent until then.

## Not included

Almost all functions in Tidal's reference are in uzupy. Tidal has more functions that its reference does not describe, and some of these are missing.

Some can be written in another way:

| Tidal | uzupy |
|---|---|
| `every 2 silent $ ...` | `.every(2, const(silence))` |
| `sine2` / `saw2` | `sine.range(-1, 1)` / `saw.range(-1, 1)` |
| `brand` / `brandBy 0.8` | `rand.fmap(lambda x: x < 0.5)` / `rand.fmap(lambda x: x < 0.8)` |
| `"1 2 3" \|** 2` | `mini("1 2 3").combine(2, pow)` |
| `euclidOff 3 8 2 $ ...` | `.euclid(3, 8, 2)` |
| `n (offadd 0.25 10 "0 1")` | `n("0 1").off(0.25, add(n(10), how="both"))` |
| `repeatCycles 2 $ s "<bd sn>"` | `cat(s("<bd sn>"), s("<bd sn>"))` |
| `zoompat 0 "<0.5 0.25>" $ ...` | `.zoom(0, "<0.5 0.25>")` |
| `louder $ ...` / `higher $ ...` / `faster $ ...` | `.mul(gain(1.2))` / `.mul(speed(1.5))` / `.hurry(2)` |

These are the main ones that have no counterpart yet:

- **Steps**: `stepcat` `stepalt` `steptake` `stepdrop` `stepzip` `expand` `contract` `extend` `pace`. In Tidal every pattern knows how many steps it has, and in uzupy it does not
- **Playing**: `nudgeAll`. Use `all(add(nudge(0.1)))` to play everything a tenth of a second later

Old and second names are left out. Use `fast` for `density`, `fast_gap` for `densityGap`, `cat` for `slowcat`, `append` for `slowAppend`, `spread` for `slowspread` and `spread_choose` for `spreadr`.

Some controls have no function of their own, such as `panwidth` and `expression`. Send them with `ctrl`, as in `.ctrl(panwidth=2)`.

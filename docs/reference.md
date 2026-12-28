# uzupy reference

Every function of uzupy with a short description and an example. To try one, run it in a file that begins with `from uzupy import *`, as described in the [README](../README.md).
If you know Tidal, [Coming from Tidal](coming-from-tidal.md) shows the same functions next to the code for Tidal.

- **[Basics](#basics)**
- **[Mini-notation](#mini-notation)**: [Notes, lengths and chords](#notes-lengths-and-chords)
- **[Playing](#playing)**: [d1 to d16](#d1-to-d16) · [mute, unmute, solo, unsolo, unmute_all, unsolo_all](#mute-unmute-solo-unsolo-unmute_all-unsolo_all) · [p](#p) · [once](#once) · [asap](#asap) · [hush, panic](#hush-panic) · [setcps, setbpm, getcps, getbpm](#setcps-setbpm-getcps-getbpm) · [enable_link, disable_link](#enable_link-disable_link) · [getnow, set_cycle, reset_cycles](#getnow-set_cycle-reset_cycles) · [all](#all) · [trigger, qtrigger, qt, mtrigger, mt, trigger_with](#trigger-qtrigger-qt-mtrigger-mt-trigger_with) · [rtrigger, ftrigger](#rtrigger-ftrigger) · [superdirt](#superdirt) · [draw_line](#draw_line)
- **[Making patterns](#making-patterns)**: [mini](#mini) · [pure, silence](#pure-silence) · [stack, overlay](#stack-overlay) · [cat](#cat) · [seq, fastcat](#seq-fastcat) · [timecat](#timecat) · [randcat, wrandcat](#randcat-wrandcat) · [append, fast_append](#append-fast_append) · [wedge](#wedge) · [run, scan](#run-scan) · [step, steps](#step-steps) · [permstep](#permstep) · [fit](#fit) · [lindenmayer](#lindenmayer) · [flatpat](#flatpat) · [const](#const)
- **[Combining values](#combining-values)**: [set](#set) · [add, sub, mul, div, mod](#add-sub-mul-div-mod) · [keep](#keep)
- **[Time](#time)**: [fast, slow](#fast-slow) · [hurry](#hurry) · [early, late](#early-late) · [rev](#rev) · [revv](#revv) · [fast_gap](#fast_gap) · [compress, zoom](#compress-zoom) · [within](#within) · [play_for](#play_for) · [inside, outside](#inside-outside) · [fast_squeeze, slow_squeeze](#fast_squeeze-slow_squeeze) · [stretch](#stretch) · [press, press_by](#press-press_by) · [swing, swing_by](#swing-swing_by) · [brak](#brak) · [rolled, rolled_by](#rolled-rolled_by) · [rolled_with](#rolled_with) · [segment](#segment) · [filter_when](#filter_when)
- **[Repeating, cutting and reordering](#repeating-cutting-and-reordering)**: [ply, ply_with](#ply-ply_with) · [stutter](#stutter) · [stripe, slowstripe](#stripe-slowstripe) · [space_out](#space_out) · [iter, iter_back](#iter-iter_back) · [palindrome](#palindrome) · [linger, trunc](#linger-trunc) · [loop_first, time_loop](#loop_first-time_loop) · [ribbon, rib](#ribbon-rib) · [reset, restart](#reset-restart) · [reset_to, restart_to](#reset_to-restart_to) · [chunk, chunk_back](#chunk-chunk_back) · [into](#into) · [chunk_into](#chunk_into) · [bite](#bite) · [shuffle, scramble](#shuffle-scramble) · [rot](#rot) · [snowball, soak](#snowball-soak) · [spread, fastspread, spread_choose](#spread-fastspread-spread_choose) · [spreadf](#spreadf)
- **[Layers and stereo](#layers-and-stereo)**: [superimpose](#superimpose) · [layer](#layer) · [off](#off) · [echo, echo_with](#echo-echo_with) · [ghost, ghost_by, ghost_with](#ghost-ghost_by-ghost_with) · [jux, jux_by](#jux-jux_by) · [jux4](#jux4) · [juxcut](#juxcut) · [spin](#spin) · [weave, weave_with](#weave-weave_with) · [stackwith](#stackwith) · [interlace](#interlace) · [tabby](#tabby)
- **[Conditions](#conditions)**: [every](#every) · [fold_every](#fold_every) · [when, when_t](#when-when_t) · [whenmod](#whenmod) · [ifp](#ifp) · [while_](#while_) · [fix, unfix](#fix-unfix) · [fix_range](#fix_range) · [unfix_range](#unfix_range) · [contrast, contrast_by](#contrast-contrast_by) · [contrast_range](#contrast_range) · [squeeze](#squeeze) · [inhabit](#inhabit) · [select, select_f](#select-select_f) · [pick_f](#pick_f)
- **[Rhythms](#rhythms)**: [struct](#struct) · [substruct](#substruct) · [mask](#mask) · [euclid, euclid_inv](#euclid-euclid_inv) · [euclid_full](#euclid_full) · [distrib](#distrib) · [beat](#beat) · [sew, stitch](#sew-stitch) · [inv](#inv) · [binary, binary_n, ascii](#binary-binary_n-ascii) · [necklace](#necklace)
- **[Randomness](#randomness)**: [rand, irand](#rand-irand) · [randrun](#randrun) · [rand_struct](#rand_struct) · [normal](#normal) · [perlin, perlin_with, perlin2, perlin2_with](#perlin-perlin_with-perlin2-perlin2_with) · [choose, cycle_choose, wchoose](#choose-cycle_choose-wchoose) · [choose_by, wchoose_by](#choose_by-wchoose_by) · [degrade, degrade_by, undegrade_by](#degrade-degrade_by-undegrade_by) · [degrade_over_by](#degrade_over_by) · [sometimes_by, always, almost_always, often, sometimes, rarely, almost_never, never](#sometimes_by-always-almost_always-often-sometimes-rarely-almost_never-never) · [some_cycles, some_cycles_by](#some_cycles-some_cycles_by) · [markov_pat](#markov_pat)
- **[Continuous signals](#continuous-signals)**: [sine, cosine, saw, isaw, tri, square](#sine-cosine-saw-isaw-tri-square) · [env_l, env_lr, env_eq, env_eq_r](#env_l-env_lr-env_eq-env_eq_r) · [range, rangex](#range-rangex) · [quantise](#quantise) · [smooth](#smooth) · [signal](#signal)
- **[Harmony](#harmony)**: [scale](#scale) · [get_scale, to_scale](#get_scale-to_scale) · [scale_with, raise_degree, lower_degree](#scale_with-raise_degree-lower_degree) · [arp](#arp) · [arpeggiate, arpg](#arpeggiate-arpg) · [arp_with](#arp_with) · [chromaticise_by](#chromaticise_by) · [scale_list, scale_table, chord_list, chord_table](#scale_list-scale_table-chord_list-chord_table) · [Scales and chords](#scales-and-chords)
- **[Samples](#samples)**: [chop](#chop) · [striate, striate_by](#striate-striate_by) · [slice, splice](#slice-splice) · [randslice](#randslice) · [grain](#grain) · [chew](#chew) · [splat](#splat) · [loop_at](#loop_at) · [smash](#smash) · [gap](#gap)
- **[Fades and transitions](#fades-and-transitions)**: [fade_in, fade_out, fade_in_from, fade_out_from](#fade_in-fade_out-fade_in_from-fade_out_from) · [xfade, xfade_in](#xfade-xfade_in) · [clutch, clutch_in](#clutch-clutch_in) · [interpolate, interpolate_in](#interpolate-interpolate_in) · [anticipate, anticipate_in](#anticipate-anticipate_in) · [jump, jump_in, jump_mod](#jump-jump_in-jump_mod) · [wait, wait_t](#wait-wait_t) · [mortal](#mortal) · [wash, wash_in](#wash-wash_in) · [histpan](#histpan)
- **[Counters and stored values](#counters-and-stored-values)**: [count, count_to](#count-count_to) · [take](#take) · [set_state](#set_state) · [ctrl_in](#ctrl_in)
- **[Whole pieces](#whole-pieces)**: [ur](#ur) · [seq_p, seq_p_loop](#seq_p-seq_p_loop)
- **[Controls](#controls)**: [Sound and pitch](#sound-and-pitch) · [Level and length](#level-and-length) · [Playing samples](#playing-samples) · [Filters](#filters) · [Modulation](#modulation) · [Distortion and lo-fi](#distortion-and-lo-fi) · [Spectral effects](#spectral-effects) · [Reverb, delay and speaker](#reverb-delay-and-speaker) · [Routing and timing](#routing-and-timing) · [MIDI](#midi) · [ctrl](#ctrl) · [Synths](#synths)
- **[Control busses](#control-busses)**
- **[mi-UGens](#mi-ugens)**: [lpg, verb, clouds, cloudsblend, rings, ripples](#lpg-verb-clouds-cloudsblend-rings-ripples)
- **[Building blocks](#building-blocks)**: [Pattern](#pattern) · [fmap, filter_values](#fmap-filter_values) · [combine](#combine) · [inner_bind, both_bind, squeeze_bind](#inner_bind-both_bind-squeeze_bind) · [MiniError](#minierror)

## Basics

A pattern describes what happens in each cycle. Play one by sending it to a slot with `<<`, and change it by chaining methods with a dot:

```python
d1 << s("bd sn").fast(2).room(0.3)
```

- **Transforms work on their own too.** `.fast(2)` on a pattern and `fast(2)` as an argument are the same, as in `jux(fast(2))`. They can be chained, as in `every(3, fast(2).rev())`, and `lambda p: p.fast(2)` works as well. `id` changes nothing, as in `off(3/16, id)`.
- **Most numbers can be patterns.** Write `.fast("<1 2>")` to change the number every cycle.
- **Lists are given one by one**, as in `.layer(rev, fast(2))`. A Python list works as well.
- **Order matters.** Transforms are applied from left to right.
- **Names of Python that are hidden** after `from uzupy import *`: `iter`, `slice` and `ascii`. If you need them, write `import builtins` and then `builtins.iter(...)`. `all` still works as usual when you give it a list.

## Mini-notation

Strings are read as mini-notation, a short way to write rhythms.

| Notation | Meaning | Example |
|---|---|---|
| `a b c` | Steps that share the cycle evenly | `s("bd sn hh")` |
| `~` | A rest. A single `-` is the same | `s("bd ~ sn ~")` |
| `[a b]` | Several steps in the time of one | `s("bd [hh hh] sn hh")` |
| `[a, b]` | Several patterns at the same time | `s("[bd sn, hh*8]")` |
| `a . b` | Groups without brackets | `s("bd sn . hh hh hh")` |
| `<a b>` | The next step each cycle | `s("bd <sn cp>")` |
| `{a b c}%4` | Takes 4 steps per cycle from the list | `s("{bd sn hh}%4")` |
| `{a b, c d e}` | Patterns of different lengths against each other | `s("{bd sn, hh hh cp}")` |
| `a*2` | Faster | `s("bd*2 sn")` |
| `a/2` | Slower | `s("bd/2 sn")` |
| `a!3` | Repeats a step. `a !` is the same as `a!2` | `s("bd!3 sn")` |
| `a@3` | Makes a step longer. `a _` is the same as `a@2` | `s("bd@3 sn")` |
| `a?` | Dropped half of the time, or with `a?0.2` a fifth of the time | `s("hh*8?")` |
| `[a \| b]` | Picks one at random each cycle | `s("[bd \| sn \| cp]")` |
| `a(3,8,2)` | A Euclidean rhythm: 3 beats spread over 8 steps, starting 2 steps in | `s("bd(3,8,2)")` |
| `0 .. 3` | Counts from one number to another | `n("0 .. 3").s("arpy")` |
| `bd:3` | Sample number 3 | `s("bd:3 sn:1")` |
| `^name` | A value stored with [`set_state`](#set_state) | `n("^mine").s("arpy")` |

### Notes, lengths and chords

**Notes** are letters from `c` to `b` with an optional `s` (sharp) or `f` (flat) and an octave, as in `c`, `ef4` or `fs5`. `c5` is the same as 0.

```python
d1 << note("c4 ef4 g4 bf4").s("superpiano")
```

**Lengths** can be written as letters wherever a number is expected: `w` (a whole cycle), `h` (half), `q` (quarter), `e` (eighth), `s` (sixteenth), `t` (third), `f` (fifth) and `x` (sixth). `3e` is three eighths. In `n` and `note`, letters are always notes.

```python
d1 << s("bd sn").off("e", crush(4))
```

**Chords** are a note, `'` and the name of a chord. More can follow, each after another `'`:

| Written as | Meaning | Example |
|---|---|---|
| `c'maj` | A C major chord | `note("c'maj e'min7").s("superpiano")` |
| `'i` | Inverted. `'ii` or `'i2` inverts it twice | `note("c'maj'i").s("superpiano")` |
| `'o` | Open: spread over a wider range | `note("c'maj'o").s("superpiano")` |
| `'d1` | Drops the highest note by an octave, `'d2` the second highest | `note("c'maj7'd2").s("superpiano")` |
| `'5` | The number of notes | `note("c'maj'5").s("superpiano")` |

`*` and `/` belong to the note before them, so for a chord that lasts two cycles write `[c'maj]/2`. All names are listed under [Scales and chords](#scales-and-chords).

## Playing

### d1 to d16

The slots that play patterns. `d1 << ...` replaces what the slot is playing and `d1.silence()` stops it.

```python
d1 << s("bd*4")
d1.silence()
```

### mute, unmute, solo, unsolo, unmute_all, unsolo_all

`d1.mute()` silences a slot for now and `d1.unmute()` brings it back. `d1.solo()` silences all others until `d1.unsolo()`. Several slots can be solo at once, and a slot that is solo is heard even if it is muted.
`unmute_all()` and `unsolo_all()` do this for all slots. Everything stays muted or solo after `hush()`.

```python
d1 << s("bd*4")
d2 << s("hh*8")

d1.solo()

unsolo_all()

d2.mute()

unmute_all()
```

### p

`p(name)` is a slot with any name you like. It can do the same as `d1`.

```python
p("drums") << s("bd sn")
```

### once

Plays one cycle of a pattern right away.

```python
once << s("trump")
```

### asap

Another name for `once`.

```python
asap << s("trump")
```

### hush, panic

`hush()` stops everything. `panic()` also cuts off the sounds that are still ringing.

```python
hush()
```

### setcps, setbpm, getcps, getbpm

`setcps(cps)` sets the tempo in cycles per second. `setbpm(bpm)` sets it in beats per minute, with 4 beats per cycle, so `setbpm(125)` is the same as `setcps(125 / 60 / 4)`. A folder can have [another number of beats](link.md#beats-in-a-cycle). `getcps()` and `getbpm()` give the current tempo. To change the tempo within a pattern, use the control `cps`.

```python
setcps(0.6)

setbpm(125)

print(getbpm())
```

### enable_link, disable_link

`enable_link()` plays in time with Ableton Live and other apps on the network that use Ableton Link. They then share the tempo and the place in the bar. `disable_link()` goes on alone. [Ableton Link](link.md) says more, and how to have it [on from the start](link.md#on-from-the-start).

```python
enable_link()
```

### getnow, set_cycle, reset_cycles

`getnow()` gives the current time in cycles. `set_cycle(cycle)` jumps to another one, and `reset_cycles()` goes back to 0. With [Ableton Link](link.md#what-is-shared) the new cycle starts with the next bar.

```python
reset_cycles()
```

### all

`all(f)` applies a transform to everything that plays. `all(id)` takes it away.

```python
all(lpf(800))
all(id)
```

### trigger, qtrigger, qt, mtrigger, mt, trigger_with

Patterns normally follow the count of cycles since the start. These make a pattern begin with its first cycle when you play it.
`trigger()` starts right away, `qtrigger()` (or `qt()`) at the next cycle, and `mtrigger(n)` (or `mt(n)`) at the next cycle that can be divided by `n`.
`trigger_with(f)` works out the start from the current time.

```python
d1 << n("<0 1 2 3>").s("arpy").qtrigger()

d1 << n("<0 1 2 3>").s("arpy").mtrigger(4)

d1 << s("bd sn").trigger_with(lambda t: round(t * 4) / 4)
```

### rtrigger, ftrigger

Like `qtrigger`, but `rtrigger()` starts at the nearest cycle and `ftrigger()` at the beginning of the current one. The start may then already be over, so that you come in a little later in the pattern.

```python
d1 << n("<0 1 2 3>").s("arpy").rtrigger()
```

### superdirt

`superdirt(host="127.0.0.1", port=57120, latency=0.2)` says where SuperDirt is and how many seconds ahead events are sent. You only need it if you do not use the defaults.

```python
superdirt(latency=0.3)
```

### draw_line

`draw_line(pattern)` prints a pattern as text, one letter per event.

```python
draw_line("a b*2 c")
```

## Making patterns

### mini

`mini(text)` turns mini-notation into a pattern. Strings in arguments are read that way already, so you only need it to calculate with them.

```python
d1 << n(mini("0 1") + "<0 3>").s("arpy")
```

### pure, silence

`pure(value)` gives a value once per cycle. `silence` is a pattern without any events.

```python
d1 << s(pure("bd"))
```

### stack, overlay

Play patterns at the same time. Both names do the same.

```python
d1 << stack(s("bd*4"), s("~ cp"), s("hh*8"))
```

### cat

Plays patterns one after another, one cycle each.

```python
d1 << cat(s("bd*4"), s("cp*2"), s("hh*8"))
```

### seq, fastcat

Fit patterns or values into one cycle, one after another. Both names do the same.

```python
d1 << seq(s("bd*2"), s("hh*3"))
```

### timecat

Like `seq`, with a length for each pattern.

```python
d1 << timecat((1, s("bd*4")), (2, s("hh*8")))
```

### randcat, wrandcat

`randcat` plays one of the patterns at random each cycle. `wrandcat` takes a weight for each, and those with more weight come more often.

```python
d1 << randcat(s("bd*2"), s("hh*3"), s("cp"))

d1 << wrandcat((s("bd*2"), 5), (s("hh*3"), 1))
```

### append, fast_append

`append(other)` alternates between two patterns, one cycle each. `fast_append(other)` fits both into one cycle.

```python
d1 << s("bd*2").append(s("hh*3"))
```

### wedge

`wedge(share, first, second)` squeezes two patterns into one cycle. The first one gets the given share of the time.

```python
d1 << wedge(1/4, s("bd*2"), s("hh*3"))
```

### run, scan

`run(n)` counts from 0 to `n` - 1 in each cycle. `scan(n)` counts one step further every cycle.

```python
d1 << n(run(8)).s("arpy")

d1 << n(scan(8)).s("arpy")
```

### step, steps

Step sequencers with one character per step. An `x` plays the sound, a digit plays that sample number, and anything else is silent. With a list of names, a digit picks the name.
`steps` takes several of them by name.

```python
d1 << s(step("sn", "x x 12 "))

d1 << s(step(["bd", "sn"], "0 1 01"))

d1 << s(steps({"cp": "x  x x", "bd": "xxxx"}))
```

### permstep

`permstep(steps, values, pattern)` divides the steps of a cycle between some values. The pattern of numbers from 0 to 1 says how.

```python
d1 << s(permstep(8, ["bd", "sn"], "<0 0.5 1>"))
```

### fit

`fit(n, values, pattern)` picks values from a list by their number, and moves on by `n` in the list each cycle. The first is number 0.

```python
d1 << s(fit(3, ["bd", "sn", "arpy", "arpy:1", "casio"], "0 [~ 1] 2 1"))
```

### lindenmayer

`lindenmayer(n, rules, start)` rewrites a text `n` times with rules such as `a:b,b:ab`. Together with `step` it makes rhythms.

```python
d1 << s(step("bd", lindenmayer(4, "x:x~x,~:~~", "x")))
```

### flatpat

Turns lists in a pattern into chords.

```python
d1 << note(flatpat(seq(pure([0, 4, 7]), pure([5, 9])))).s("superpiano")
```

### const

`const(pattern)` is a transform that plays another pattern instead.

```python
d1 << s("bd sn").every(4, const(s("hh*8")))
```

## Combining values

### set

Sets controls and replaces those that are already there. Chaining a control does the same: `.room(0.5)` is `.set(room(0.5))`.

```python
d1 << s("bd sn").set(room(0.5))
```

### add, sub, mul, div, mod

Calculate with the numbers of two patterns. Between patterns of plain numbers, `+` `-` `*` `/` and `%` do the same.

```python
d1 << note("0 2 4 7").s("superpiano").add(note("<0 5>"))

d1 << s("hh*8").gain(1).mul(gain("1 0.8"))
```

### keep

The opposite of `set`: values that are already there stay as they are.

```python
d1 << s("bd sn").n("3").keep(n(5)).keep(room(0.3))
```

The rhythm comes from the pattern on the left. With `how="right"` it comes from the argument, and with `how="both"` from both. This works for all of the methods above.

```python
d1 << note("0 7").s("superpiano").add(note("0 3 5"), how="both")
```

## Time

### fast, slow

`fast(n)` plays a pattern `n` times faster and `slow(n)` `n` times slower.

```python
d1 << s("bd sn").fast(2)
```

### hurry

Like `fast`, and also speeds up the samples.

```python
d1 << s("bev*2").hurry("<1 2>")
```

### early, late

Shift a pattern in time by a number of cycles.

```python
d1 << stack(s("bd*4"), s("cp*4").late(1/8))
```

### rev

Plays each cycle backwards.

```python
d1 << n("0 .. 7").s("arpy").rev()
```

### revv

Plays the whole pattern backwards. The order of the cycles is reversed as well, while `rev` turns around each cycle on its own.

```python
d1 << n("<[0 1] [2 3] [4 5] [6 7]>").s("arpy").revv()
```

### fast_gap

`fast_gap(n)` speeds up each cycle without repeating it, so the rest of the cycle is silent.

```python
d1 << s("bd sn").fast_gap(2)
```

### compress, zoom

`compress(start, stop)` squeezes each cycle into one part of it. `zoom(start, stop)` does the opposite and stretches one part of it to the whole cycle.

```python
d1 << s("bd sn").compress(1/4, 3/4)

d1 << s("bd*2 hh*3 [sn bd]*2 drum").zoom(1/4, 3/4)
```

### within

`within(start, stop, f)` applies a transform to only one part of each cycle.

```python
d1 << s("bd*2 sn").within(0, 1/2, fast(2))
```

### play_for

`play_for(start, stop)` plays only from one cycle to another, and is silent before and after. With `qtrigger`, the cycles are counted from when you play it.

```python
d1 << s("bd*2 sn").play_for(0, 4).qtrigger()
```

### inside, outside

`inside(n, f)` applies a transform as if the pattern were `n` times slower, and `outside(n, f)` as if it were faster. `outside(4, rev)` reverses four cycles at a time.

```python
d1 << n("0 1 2 3").s("arpy").inside(2, rev)

d1 << n("<[0 1] [2 3] [4 5] [6 7]>").s("arpy").outside(4, rev)
```

### fast_squeeze, slow_squeeze

Like `fast` and `slow`, but a whole cycle is squeezed into each step of the argument.

```python
d1 << s("bd sn").fast_squeeze("1 2")
```

### stretch

Takes away the silence at both ends of a cycle and stretches the rest to fill it.

```python
d1 << s("~ bd sn ~").stretch()
```

### press, press_by

`press()` moves each event to the middle of its step. `press_by(share)` sets how far.

```python
d1 << stack(s("hh*4"), s("cp*4").press())
```

### swing, swing_by

`swing(n)` gives a swing feel, with `n` beats per cycle. `swing_by(share, n)` also sets by how much the second half of each beat is delayed.

```python
d1 << s("hh*8").swing(4)

d1 << s("hh*8").swing_by(1/6, 4)
```

### brak

Makes a pattern sound like a breakbeat: every other cycle is squeezed into half a cycle and starts a quarter later.

```python
d1 << s("[feel feel:3, hc:3 hc:2 hc:4 ho:1]").brak()
```

### rolled, rolled_by

`rolled()` plays chords like a strummed guitar, one note after another. `rolled_by(share)` sets how much of the chord this takes. With a negative number it starts from the last note.

```python
d1 << note("<c'maj e'min>").s("superpiano").rolled()

d1 << note("<c'maj e'min>").s("superpiano").rolled_by("<0.5 -0.25>")
```

### rolled_with

The same as `rolled_by`.

```python
d1 << note("<c'maj e'min>").s("superpiano").rolled_with(1/8)
```

### segment

`segment(n)` takes `n` values per cycle. It turns a continuous signal into steps.

```python
d1 << note(saw.range(0, 12).segment(8)).s("superpiano")
```

### filter_when

Keeps only the events whose start passes a test.

```python
d1 << s("hh*8").filter_when(lambda t: t % 1 < 0.75)
```

## Repeating, cutting and reordering

### ply, ply_with

`ply(n)` repeats each event `n` times within its own time. `ply_with(n, f)` applies a transform once more to each repeat.

```python
d1 << s("bd ~ sn cp").ply("2 3")

d1 << s("bd ~ sn cp").ply_with(3, mul(gain(0.8)))
```

### stutter

`stutter(n, time)` plays the pattern `n` times, each time `time` cycles later.

```python
d1 << s("bd sn").stutter(4, 1/16)
```

### stripe, slowstripe

`stripe(n)` repeats a pattern `n` times per cycle, at random speeds that still fill the cycle exactly. `slowstripe(n)` does so over `n` cycles.

```python
d1 << s("bd sn hh cp").stripe(2)
```

### space_out

Repeats the pattern with a length for each repeat.

```python
d1 << s("bd sn hh").space_out(1, 1/2, 1/4)
```

### iter, iter_back

`iter(n)` starts 1/`n` of a cycle later in the pattern every cycle. `iter_back(n)` moves in the other direction.

```python
d1 << s("bd hh sn cp").iter(4)
```

### palindrome

Plays every other cycle backwards.

```python
d1 << n("0 .. 7").s("arpy").palindrome()
```

### linger, trunc

`linger(share)` repeats only the first part of each cycle, and with a negative number the last part, backwards. `trunc(share)` plays the first part once and leaves the rest silent.

```python
d1 << n("0 2 [3 4] 2").s("arpy").linger("<1 0.5 0.25>")

d1 << n("0 2 [3 4] 2").s("arpy").trunc(0.75)
```

### loop_first, time_loop

`loop_first()` repeats the first cycle for ever, and `time_loop(n)` the first `n` cycles.

```python
d1 << n("<0 1 2 3>*2").s("arpy").time_loop(2)
```

### ribbon, rib

`ribbon(offset, cycles)` cuts a piece out of a pattern and loops it. This is a way to keep a random phrase that you like. `rib` is short for it.

```python
d1 << n(irand(8).segment(8)).s("arpy").ribbon(10, 1)
```

### reset, restart

Start a pattern again at every `t` of a rhythm. It is silent at `f`. `reset` starts again with the current cycle, and `restart` with the first cycle of the pattern.

```python
d1 << n("0 .. 7").s("arpy").reset("t(3,8)")

d1 << n("<0 1 2 3> 4 5 6").s("arpy").restart("t f t*2")
```

### reset_to, restart_to

Like `reset` and `restart`, but numbers say where to start: 0.25 is a quarter into the cycle. With `restart_to`, 2 is the start of cycle 2.

```python
d1 << n("0 .. 7").s("arpy").reset_to("0 0.25 <0.5 0.75>")

d1 << n("<0 1 2 3> 4 5 6").s("arpy").restart_to("0 <1 2>")
```

### chunk, chunk_back

`chunk(n, f)` divides the pattern into `n` parts and applies a transform to one of them each cycle. `chunk_back(n, f)` begins with the last part.

```python
d1 << s("bd sn hh cp").chunk(4, hurry(2))
```

### into

`into(pieces, f)` cuts the pattern into pieces with a rhythm of `t` and `f`. It loops each piece with `t` on its own and applies a transform to it. With `hurry(2)`, for example, a piece is heard twice instead of the next one coming early.

```python
d1 << s("bd sn hh cp").into("t f", hurry(2))
```

### chunk_into

Like `chunk`, but the transform is applied to the part on its own, as with `into`.

```python
d1 << s("bd sn hh cp").chunk_into(4, hurry(2))
```

### bite

`bite(n, pattern)` cuts each cycle into `n` parts and plays them in the order of a pattern.

```python
d1 << n("0 .. 7").s("arpy").bite(4, "0 2*2 <1 3>")
```

### shuffle, scramble

Cut each cycle into `n` parts and play them in random order. `shuffle(n)` plays each part once, and `scramble(n)` picks any part every time.

```python
d1 << n("0 .. 7").s("arpy").shuffle(8)

d1 << n("0 .. 7").s("arpy").scramble(8)
```

### rot

`rot(n)` moves the values `n` events to the left and leaves the rhythm as it is.

```python
d1 << n("0 ~ 2 [3 4]").s("arpy").rot("<0 1 2>")
```

### snowball, soak

Build up a pattern by applying a transform once more each cycle. `soak(depth, f)` plays the changed pattern, and starts again after `depth` cycles. `snowball(depth, combine, f)` also combines it with the versions before.

```python
d1 << s("bd sn").soak(4, hurry(1.25))

d1 << note("0 ~ 2 ~").s("superpiano").snowball(3, overlay, add(note(4)))
```

### spread, fastspread, spread_choose

`spread(f, a, b, ...)` uses the next value for a transform each cycle. `fastspread` goes through all of them in one cycle, and `spread_choose` picks one at random each cycle.

```python
d1 << s("bd sn hh cp").spread(fast, 1, 2, 1.5)

d1 << s("ho:4*2").fastspread(chop, 1, 4, 8)
```

### spreadf

Applies the next of several transforms each cycle.

```python
d1 << s("bd sn hh cp").spreadf(rev, fast(2), degrade)
```

## Layers and stereo

### superimpose

`superimpose(f)` plays a copy with a transform on top of the original.

```python
d1 << s("bd sn").superimpose(hurry(2))
```

### layer

Plays the results of several transforms at the same time.

```python
d1 << s("bd sn cp hh").layer(rev, fast(2))
```

### off

`off(time, f)` plays a copy later, with a transform applied. With `id` the copy stays as it is.

```python
d1 << note("0 3 7").s("superpiano").off(1/8, add(note(12)))

d1 << s("bd sn").off(3/16, id)
```

### echo, echo_with

`echo(n, time, feedback)` plays `n` copies, each one `time` cycles later and quieter. `echo_with(n, time, f)` applies a transform instead of making them quieter.

```python
d1 << s("bd sn").echo(4, 1/8, 0.6)

d1 << s("arpy").echo_with(4, 1/8, add(note(3)))
```

### ghost, ghost_by, ghost_with

`ghost()` adds quieter copies after each event, like the ghost notes of a drummer. `ghost_by(time)` sets how far away they are, and `ghost_with(time, f)` how they are changed.

```python
d1 << s("~ sn").ghost()

d1 << s("~ sn").ghost_with(1/16, mul(gain(0.8)))
```

### jux, jux_by

`jux(f)` plays the original on the left and a copy with a transform on the right. `jux_by(amount, f)` moves them less far apart, with 0 for the middle.

```python
d1 << n("0 .. 7").s("arpy").jux(rev)

d1 << n("0 .. 7").s("arpy").jux_by(0.5, rev)
```

### jux4

Like `jux`, for a SuperDirt with 4 speakers. The original plays at `pan` 5/8 and the changed copy at 1/8.

```python
d1 << n("0 .. 7").s("arpy").jux4(rev)
```

### juxcut

Like `jux`, but each side has a cut group of its own. Each sound then stops the one before it on the same side, so that long samples do not pile up.

```python
d1 << s("bev*2").juxcut(hurry(2))
```

### spin

`spin(n)` layers `n` copies, each shifted in time and panned to another place.

```python
d1 << s("drum*3 drum:3*2").spin(4)
```

### weave, weave_with

`weave(cycles, base, a, b, ...)` applies one slow control pattern to several patterns, each of them shifted a little further. `weave_with` takes transforms, which are applied to the base.

```python
d1 << weave(16, pan(sine), s("bd sn cp"), s("casio casio:1"))

d1 << weave_with(3, s("bd*4"), fast(2), chop(4))
```

### stackwith

`stackwith(base, a, b, ...)` applies one control pattern to several patterns, each of them shifted a little further. Unlike `weave`, it does not slow it down.

```python
d1 << stackwith(pan(sine), s("bd*4"), s("hh*8"), s("cp(3,8)"))
```

### interlace

`interlace(first, second)` plays two patterns at the same time and distorts them in turn with `shape`, over 16 cycles.

```python
d1 << interlace(s("bd*4"), s("hh*3"))
```

### tabby

`tabby(n, first, second)` weaves two patterns together like cloth, with `n` threads each way.

```python
d1 << tabby(8, s("bd*8"), s("hh*8"))
```

## Conditions

### every

`every(n, f)` applies a transform once every `n` cycles. `offset` says in which of them.

```python
d1 << s("bd sn").every(3, fast(2))

d1 << s("bd sn").every(4, rev, offset=3)
```

### fold_every

Applies `every` once for each number.

```python
d1 << s("bd sn hh cp").fold_every([3, 4], fast(2))
```

### when, when_t

`when(test, f)` applies a transform in the cycles whose number passes a test. The test of `when_t(test, f)` gets the exact time instead.

```python
d1 << s("bd sn").when(lambda cycle: cycle % 4 == 3, rev)

d1 << s("bd*4").when_t(lambda t: t % 1 > 0.5, hurry(2))
```

### whenmod

`whenmod(a, b, f)` applies a transform while the cycle number modulo `a` is `b` or more. With `whenmod(8, 6, f)` these are the last 2 of every 8 cycles.

```python
d1 << s("bd sn").whenmod(8, 6, rev)
```

### ifp

`ifp(test, f, g)` applies `f` in the cycles whose number passes a test, and `g` in the others.

```python
d1 << s("bd sn").ifp(lambda cycle: cycle % 2 == 0, fast(2), rev)
```

### while_

`while_(rhythm, f)` applies a transform while a rhythm of `t` and `f` is `t`.

```python
d1 << s("bd*4 sn*4").while_("t f t t", crush(4))
```

### fix, unfix

`fix(f, test)` applies a transform only to the events with certain values. `unfix` applies it to all others.

```python
d1 << s("drum*2 bd sn").fix(crush(4), s("drum"))
```

### fix_range

Like `fix`, with the lowest and highest value for each control.

```python
d1 << n("0 .. 7").s("drum").fix_range(crush(4), {"n": (3, 5)})
```

### unfix_range

Applies a transform to all the events that `fix_range` would leave alone.

```python
d1 << n("0 .. 7").s("drum").unfix_range(crush(4), {"n": (3, 5)})
```

### contrast, contrast_by

`contrast(f, g, test)` applies `f` to the events with certain values and `g` to the others. `contrast_by(compare, f, g, test)` compares them with a function.

```python
d1 << n("0 1 2 3").s("drum").contrast(crush(4), speed(2), n("1"))

d1 << n("0 1 2 3").s("drum").contrast_by(lambda test, value: value >= test, crush(4), speed(2), n("2"))
```

### contrast_range

Like `contrast`, with the lowest and highest value for each control. Give a word twice, as in `{"s": ("bd", "bd")}`.

```python
d1 << n("0 .. 7").s("drum").contrast_range(crush(4), speed(2), {"n": (3, 5)})
```

### squeeze

`squeeze(pattern, a, b, ...)` picks patterns by number and squeezes a whole cycle into each step.

```python
d1 << squeeze("0 1*2", s("bd sn"), s("hh*3"))
```

### inhabit

Like `squeeze`, but picks the patterns by name.

```python
d1 << inhabit({"a": s("bd*2"), "b": s("sn cp")}, "a b a")
```

### select, select_f

`select(pattern, a, b, ...)` picks a pattern with a number from 0 to 1. `select_f` does the same with transforms.

```python
d1 << select("<0 0.5 1>", s("bd*4"), s("sn*2"), s("hh*8"))

d1 << s("bd sn").select_f("<0 0.5>", rev, hurry(2))
```

### pick_f

Picks a transform by its number.

```python
d1 << s("bd sn hh cp").pick_f("<0 1 2>", rev, fast(2), degrade)
```

## Rhythms

### struct

`struct(rhythm)` plays a pattern in a rhythm of `t` (on) and `f` (off).

```python
d1 << note("<0 3 7>").s("superpiano").struct("t f t t")
```

### substruct

Like `struct`, but squeezes a whole cycle of the pattern into each `t`.

```python
d1 << s("bd sn").substruct("t t*2")
```

### mask

Silences a pattern where a rhythm is off. The pattern keeps its own rhythm.

```python
d1 << s("hh*8").mask("1 0 1 1")
```

### euclid, euclid_inv

`euclid(k, n, rotation=0)` spreads `k` repeats as evenly as possible over `n` steps, like `bd(3,8)` in the mini-notation. `euclid_inv` plays the steps in between.

```python
d1 << s("bd").euclid(3, 8)

d1 << stack(s("bd").euclid(3, 8), s("hh").euclid_inv(3, 8))
```

### euclid_full

`euclid_full(k, n, other)` plays another pattern in the steps in between.

```python
d1 << s("bd").euclid_full(3, 8, s("hh"))
```

### distrib

A Euclidean rhythm made out of another one. `distrib(5, 9, 16)` plays 5 of the 9 beats of `euclid(9, 16)`.

```python
d1 << s("hh").distrib(5, 9, 16)
```

### beat

`beat(steps, n)` divides the cycle into `n` steps and plays the pattern at some of them, counted from 0.

```python
d1 << stack(s("bd").beat("0,7,10", 16), s("sn").beat("4,12", 16))
```

### sew, stitch

Switch between two patterns with a rhythm: the first plays while it is on, and the second while it is off. In `sew` the patterns keep their own rhythm, and in `stitch` they take that of the switch.

```python
d1 << sew("t f", s("bd*4"), s("hh*8"))

d1 << stitch("t f t t", s("bd"), s("sn"))
```

### inv

Swaps on and off.

```python
d1 << s("hh").struct(inv("t f t t"))
```

### binary, binary_n, ascii

Rhythms made from the binary digits of numbers, or of the letters of a word. `binary` gives 8 digits, and `binary_n(n, number)` gives `n`.

```python
d1 << s("hh").struct(binary("<146 85>"))

d1 << s("hh").struct(binary_n(4, 5))

d1 << s("hh").struct(ascii("uzu"))
```

### necklace

`necklace(steps, a, b, ...)` gives the distances between the beats, with a number of steps per cycle.

```python
d1 << s("bd").struct(necklace(12, 4, 2))
```

## Randomness

Random values depend on the time, so a pattern gives the same ones when you play the same cycle again.

### rand, irand

`rand` gives random numbers from 0 to 1, and `irand(n)` random whole numbers from 0 to `n` - 1.

```python
d1 << s("hh*8").pan(rand)

d1 << n(irand(8).segment(8)).s("arpy")
```

### randrun

`randrun(n)` gives the numbers from 0 to `n` - 1 in a new order every cycle.

```python
d1 << n(randrun(8)).s("arpy")
```

### rand_struct

`rand_struct(n)` divides each cycle into `n` steps of random length. Their values are the numbers from 0 to `n` - 1.

```python
d1 << n(rand_struct(5)).s("arpy")
```

### normal

Random numbers that change all the time, like `rand`, but with more in the middle than at the ends. As in Tidal 1.10, they never go above 0.5, and about half of them are exactly 0.5.

```python
d1 << s("hh*16").gain(normal.range(0.8, 1.4))
```

### perlin, perlin_with, perlin2, perlin2_with

Smooth noise from 0 to 1, for slow random movements. `perlin` changes with the time. The others let patterns say where in the noise to look: `perlin_with(x)`, `perlin2(y)` with the time as the first dimension, and `perlin2_with(x, y)`.

```python
d1 << s("hh*16").lpf(perlin.range(500, 5000))

d1 << s("hh*16").pan(perlin2_with(cosine * 2, sine * 2))
```

### choose, cycle_choose, wchoose

`choose(a, b, ...)` picks one of the options at random, and `cycle_choose` picks once per cycle. `wchoose` takes a weight for each option. Every option is a single value, not mini-notation.

```python
d1 << s(choose("bd", "sn", "cp").segment(8))

d1 << s("arpy*4").n(cycle_choose(0, 2, 7))

d1 << s(wchoose(("bd", 3), ("sn", 1)).segment(8))
```

### choose_by, wchoose_by

Like `choose` and `wchoose`, but a pattern of numbers from 0 to 1 does the choosing.

```python
d1 << s(choose_by("0 0.25 0.5", "bd", "sn", "hh", "cp"))

d1 << s(wchoose_by(rand.segment(8), ("bd", 3), ("sn", 1)))
```

### degrade, degrade_by, undegrade_by

`degrade()` drops half of the events at random, and `degrade_by(amount)` the given share. `undegrade_by(amount)` plays exactly those that `degrade_by` drops.

```python
d1 << s("hh*16").degrade_by(0.3)
```

### degrade_over_by

`degrade_over_by(n, amount)` is like `degrade_by`, but drops the same events for `n` cycles, so that a random rhythm repeats before it changes. If the amount is a pattern, it becomes `n` times slower too.

```python
d1 << s("hh*16").degrade_over_by(4, 0.5)
```

### sometimes_by, always, almost_always, often, sometimes, rarely, almost_never, never

Apply a transform to a random selection of events. `sometimes_by(amount, f)` sets the share. The others stand for 100%, 90%, 75%, 50%, 25%, 10% and 0%.

```python
d1 << s("hh*8").sometimes(speed(2))

d1 << s("hh*8").sometimes_by(0.3, crush(4))
```

### some_cycles, some_cycles_by

Like `sometimes` and `sometimes_by`, but for whole cycles instead of single events.

```python
d1 << s("bd sn hh cp").some_cycles(fast(2))
```

### markov_pat

`markov_pat(n, start, table)` gives `n` steps per cycle of a Markov chain. Row 0 of the table says how likely each number is after a 0, row 1 after a 1 and so on.

```python
d1 << s("bd*8").n(markov_pat(8, 1, [[0, 1], [0.5, 0.5]]))
```

## Continuous signals

These change all the time. Use them for controls, or turn them into steps with `segment`.

### sine, cosine, saw, isaw, tri, square

Waves from 0 to 1, one per cycle. `saw` rises, `isaw` falls, and `tri` goes up and down.

```python
d1 << s("hh*16").pan(sine.slow(2))
```

### env_l, env_lr, env_eq, env_eq_r

Curves that change only once, during cycle 0, and stay as they are after that. `env_l` rises from 0 to 1 in a straight line and `env_lr` falls from 1 to 0. `env_eq` falls and `env_eq_r` rises in a curve that suits crossfades. Use `slow` to make them longer, and `qtrigger` to start them when you play the pattern.

```python
d1 << s("hh*8").gain(env_l.slow(4)).qtrigger()
```

### range, rangex

`range(low, high)` scales values from 0–1 to another range. `rangex` does the same on an exponential curve, which suits frequencies.

```python
d1 << s("supersaw*8").note("c3").lpf(sine.slow(4).range(300, 3000))

d1 << s("supersaw*8").note("c3").lpf(sine.slow(4).rangex(300, 3000))
```

### quantise

`quantise(n)` rounds values to the nearest 1/`n`.

```python
d1 << s("hh*16").pan(saw.quantise(4))
```

### smooth

Glides between the values of a pattern.

```python
d1 << s("hh*16").pan(smooth("0 1 0.5 1").slow(4))
```

### signal

`signal(f)` makes your own signal out of a function of the time.

```python
d1 << s("hh*16").pan(signal(lambda t: float(t) % 0.5))
```

## Harmony

### scale

`scale(name, steps)` turns the steps of a scale into notes. Steps beyond the last one go on in the next octave.

```python
d1 << note(scale("major", "0 .. 7")).s("superpiano")
```

### get_scale, to_scale

`get_scale(scales)` makes a `scale` function that also knows your own scales. `to_scale(notes, steps, octave=12)` takes the notes instead of a name.

```python
my_scale = get_scale({"techno": [0, 2, 3, 5, 7, 8, 10]})
d1 << note(my_scale("techno", "0 .. 7")).s("superpiano")

d1 << note(to_scale([0, 2, 7], "0 1 2 3")).s("superpiano")
```

### scale_with, raise_degree, lower_degree

`scale_with(name, f, steps)` is like `scale`, but changes the notes of the scale first. `raise_degree(n)` and `lower_degree(n)` move one of them by a semitone, counted from 0. A function that is given the list of notes and returns another works as well.

```python
d1 << note(scale_with("major", raise_degree(3), "0 .. 7")).s("superpiano")

d1 << note(scale_with("major", lambda notes: notes[:4], "0 .. 7")).s("superpiano")
```

### arp

`arp(mode)` plays the notes of a chord one after another. The modes are `up`, `down`, `updown`, `downup`, `up&down`, `down&up`, `converge`, `diverge`, `disconverge`, `pinkyup`, `pinkyupdown`, `thumbup` and `thumbupdown`.

```python
d1 << note("<c'maj'5 e'min7>").s("superpiano").arp("<up updown>")
```

### arpeggiate, arpg

Play the notes of a chord from first to last. Both names do the same.

```python
d1 << note("<c'maj e'min7>").s("superpiano").arpeggiate()
```

### arp_with

`arp_with(f)` is like `arp` with an order of your own. The function is given the list of notes of a chord and returns the notes to play.

```python
d1 << note("<c'maj e'min7>").s("superpiano").arp_with(lambda notes: notes[::-1] + notes)
```

### chromaticise_by

`chromaticise_by(n)` turns each note into a run of semitones, `n` steps up or with a negative number down. Use it on numbers, before `n` or `note`.

```python
d1 << note(chromaticise_by("<1 3 -2>")("0 4 7")).s("superpiano")
```

### scale_list, scale_table, chord_list, chord_table

`scale_list` and `chord_list` hold all of the names as text. The tables hold their notes.

```python
print(scale_list)
print(chord_table["maj7"])
```

### Scales and chords

<details>
<summary>All 76 scales</summary>

`minPent`, `majPent`, `ritusen`, `egyptian`, `kumai`, `hirajoshi`, `iwato`, `chinese`, `indian`, `pelog`, `prometheus`, `scriabin`, `gong`, `shang`, `jiao`, `zhi`, `yu`, `whole`, `wholetone`, `augmented`, `augmented2`, `hexMajor7`, `hexDorian`, `hexPhrygian`, `hexSus`, `hexMajor6`, `hexAeolian`, `major`, `ionian`, `dorian`, `phrygian`, `lydian`, `mixolydian`, `aeolian`, `minor`, `locrian`, `harmonicMinor`, `harmonicMajor`, `melodicMinor`, `melodicMinorDesc`, `melodicMajor`, `bartok`, `hindu`, `todi`, `purvi`, `marva`, `bhairav`, `ahirbhairav`, `superLocrian`, `romanianMinor`, `hungarianMinor`, `neapolitanMinor`, `enigmatic`, `spanish`, `leadingWhole`, `lydianMinor`, `neapolitanMajor`, `locrianMajor`, `diminished`, `octatonic`, `diminished2`, `octatonic2`, `messiaen1`, `messiaen2`, `messiaen3`, `messiaen4`, `messiaen5`, `messiaen6`, `messiaen7`, `chromatic`, `bayati`, `hijaz`, `sikah`, `rast`, `saba`, `iraq`

</details>

<details>
<summary>All 134 chords, where = stands between names of the same chord</summary>

`major` = `maj` = `M`, `aug` = `plus` = `sharp5`, `six` = `6`, `sixNine` = `six9` = `sixby9` = `6by9`, `major7` = `maj7` = `M7`, `major9` = `maj9` = `M9`, `add9`, `major11` = `maj11` = `M11`, `add11`, `major13` = `maj13` = `M13`, `add13`, `dom7`, `dom9`, `dom11`, `dom13`, `sevenFlat5` = `7f5`, `sevenSharp5` = `7s5`, `sevenFlat9` = `7f9`, `nine`, `eleven` = `11`, `thirteen` = `13`, `minor` = `min` = `m`, `diminished` = `dim`, `minorSharp5` = `msharp5` = `mS5`, `minor6` = `min6` = `m6`, `minorSixNine` = `minor69` = `min69` = `minSixNine` = `m69` = `mSixNine` = `m6by9`, `minor7flat5` = `minor7f5` = `min7flat5` = `min7f5` = `m7flat5` = `m7f5`, `minor7` = `min7` = `m7`, `minor7sharp5` = `minor7s5` = `min7sharp5` = `min7s5` = `m7sharp5` = `m7s5`, `minor7flat9` = `minor7f9` = `min7flat9` = `min7f9` = `m7flat9` = `m7f9`, `minor7sharp9` = `minor7s9` = `min7sharp9` = `min7s9` = `m7sharp9` = `m7s9`, `diminished7` = `dim7`, `minor9` = `min9` = `m9`, `minor11` = `min11` = `m11`, `minor13` = `min13` = `m13`, `minorMajor7` = `minMaj7` = `mmaj7`, `one` = `1`, `five` = `5`, `sus2`, `sus4`, `sevenSus2` = `7sus2`, `sevenSus4` = `7sus4`, `nineSus4` = `ninesus4` = `9sus4`, `sevenFlat10` = `7f10`, `nineSharp5` = `9sharp5` = `9s5`, `minor9sharp5` = `minor9s5` = `min9sharp5` = `min9s5` = `m9sharp5` = `m9s5`, `sevenSharp5flat9` = `7s5f9`, `minor7sharp5flat9` = `m7sharp5flat9`, `elevenSharp` = `11s`, `minor11sharp` = `m11sharp` = `m11s`

</details>

## Samples

### chop

`chop(n)` cuts each sample into `n` parts and plays them one after another.

```python
d1 << s("bev").chop(16).rev()
```

### striate, striate_by

`striate(n)` also cuts samples into parts, but plays the first part of all samples, then the second and so on. `striate_by(n, size)` sets the size of the parts, so that they can overlap.

```python
d1 << s("ho ho:2 ho:3 hc").striate(3)

d1 << s("bev").striate_by(32, 1/16)
```

### slice, splice

`slice(n, pattern)` cuts samples into `n` parts and picks them with a pattern. `splice` also changes the speed of each part so that it fills its step.

```python
d1 << s("bev").slice(8, "0 2 <3 5> 7")

d1 << s("bev").splice(8, "0 [2 3] <5 6> 7")
```

### randslice

`randslice(n)` cuts samples into `n` parts and plays one of them at random.

```python
d1 << s("bev*8").randslice(32)
```

### grain

`grain(start, length)` plays a piece of each sample. 0 is the start of the sample and 1 its end. `grain("0.2:0.3")` takes the start and the end instead.

```python
d1 << s("bev*4").grain("0 0.2 0.4 0.6", 0.1)

d1 << s("bev*4").grain("0:0.1 <0.2:0.3 0.5:0.8>")
```

### chew

Like `bite`, but changes the speed of the samples instead of the space between them.

```python
d1 << n("0 .. 7").s("drum").chew(4, "0 1 [2 1]")
```

### splat

`splat(n, other)` squeezes a cycle of another pattern into each event, cut into `n` parts as with `chop`.

```python
d1 << s("bd sn").splat(4, s("bev hh*2"))
```

### loop_at

`loop_at(n)` fits a sample to `n` cycles by changing its speed.

```python
d1 << s("breaks125").chop(8).loop_at(2)
```

### smash

`smash(n, a, b, ...)` applies `striate(n)` and slows the result down by the next number each cycle. With `chop=True` it uses `chop`.

```python
d1 << s("ho ho:2 ho:3 hc").smash(3, 2, 3, 4)
```

### gap

Like `chop`, but every other part of the cycle is silent.

```python
d1 << s("bev").gap(8)
```

## Fades and transitions

### fade_in, fade_out, fade_in_from, fade_out_from

Let more and more events through, or fewer and fewer, during the first cycles. `fade_in(cycles)` and `fade_out(cycles)` begin at cycle 0, and `fade_in_from(start, cycles)` and `fade_out_from(start, cycles)` at another one. With `qtrigger()` they begin when you play them.

```python
d1 << s("hh*16").fade_in(8).qtrigger()
```

The following replace `d1 <<` when you change a pattern. The first argument is the slot, as a number or a name.

### xfade, xfade_in

Crossfade the volume from the old pattern to the new one, over 4 cycles or as many as you like.

```python
xfade(1) << s("hh*8")

xfade_in(1, 8) << s("bd*4")
```

### clutch, clutch_in

The events of the old pattern disappear one by one while those of the new one appear, over 2 cycles or as many as you like.

```python
clutch_in(1, 4) << s("hh*8")
```

### interpolate, interpolate_in

Move the values of the controls from the old pattern to the new one, over 4 cycles or as many as you like. The new pattern stays tied to the old one until you play it again with `d1 <<`.

```python
interpolate_in(1, 8) << s("arpy*8").speed(2)
```

### anticipate, anticipate_in

Build up tension with echoes that get closer and closer, over 8 cycles or as many as you like, and then change.

```python
anticipate_in(1, 4) << s("bd*4")
```

### jump, jump_in, jump_mod

Change without a fade. `jump(slot)` changes at once, `jump_in(slot, cycles)` after some cycles, and `jump_mod(slot, n)` at the next cycle that can be divided by `n`. With `aligned=True`, `jump_in` waits for the start of a cycle.

```python
jump_mod(1, 4) << s("hh*8")

jump_in(1, 2, aligned=True) << s("bd*4")
```

### wait, wait_t

`wait(slot, cycles)` is silent for some cycles before the new pattern starts. `wait_t(transition, cycles)` pauses before another transition.

```python
wait(1, 2) << s("hh*8")

wait_t(xfade_in(1, 8), 4) << s("bd*4")
```

### mortal

`mortal(slot, cycles, release)` changes at once, but the new pattern plays only for some cycles. After that its events disappear one after another, until it is silent `release` cycles later.

```python
mortal(1, 4, 2) << s("arpy*8").n("0 .. 7")
```

### wash, wash_in

`wash_in(slot, f, cycles)` applies a transform to the old pattern for some cycles and then changes. `wash(slot, old, new, delay, cycles_old, cycles_new)` waits for `delay` cycles, applies the transform `old` to the old pattern, and then `new` to the new one.

```python
wash_in(1, chop(8), 4) << s("hh*8")

wash(1, fast(2), coarse(4), 1, 2, 3) << s("bd*4")
```

### histpan

`histpan(slot, n)` plays the last `n` patterns of a slot together, spread from left to right.

```python
histpan(1, 3) << s("cp*2")
```

## Counters and stored values

### count, count_to

`count(name)` counts the events that are played: 0, 1, 2 and so on. `count_to(name, limit)` starts again when it reaches the limit.

```python
d1 << s("arpy*4").n(count_to("a", 5))
```

### take

`take(name, values)` takes the next value of a list for every event.

```python
d1 << s("arpy*4").n(take("b", [0, 2, 7]))
```

### set_state

`set_state(name, value)` stores a number or a pattern. Patterns read it with `^name` and follow when it changes.

```python
set_state("tune", "0 3 <5 7>")

d1 << n("^tune").s("arpy")
```

### ctrl_in

`ctrl_in(name, default)` is the last value that came in from outside, such as that of a knob on a MIDI controller. Until one comes in, it is the default, or 0 if you leave that out. `^23` in the mini-notation is the same but silent until then. [MIDI](midi.md#using-knobs-and-keys) shows how to connect a controller.

```python
d1 << s("bd*8").lpf(ctrl_in(23, 0.5).rangex(200, 8000))
```

## Whole pieces

### ur

`ur(cycles, form, patterns, effects)` plays named patterns in the order of another pattern that lasts the given number of cycles. A name after a colon applies a transform.

```python
d1 << ur(8, "[a, b] a:quick", {"a": s("bd*4"), "b": s("hh*8")}, {"quick": hurry(2)})
```

### seq_p, seq_p_loop

Play patterns from one cycle to another. `seq_p` plays the piece once, starting from cycle 0, so run `reset_cycles()` to hear it. `seq_p_loop` repeats it.

```python
d1 << seq_p((0, 12, s("bd*4")), (4, 8, s("hh*8")))
reset_cycles()

d1 << seq_p_loop((0, 4, s("bd*4")), (2, 4, s("hh*8"))).qtrigger()
```

## Controls

Controls set the parameters of the sound. Chain them, as in `s("bd").room(0.5)`, or use them on their own as arguments, as in `every(3, room(0.5))`. Names in the same row are the same control.

### Sound and pitch

| Control | What it does |
|---|---|
| `s`, `sound` | The name of a sample or synth. `s("bd:3")` also sets `n` |
| `n` | The number of the sample, or a note for synths |
| `note`, `up` | The pitch in semitones, where 0 is the original pitch of a sample. Also takes note names and chords |
| `midinote` | The pitch as a MIDI note number, where 60 is the same as `note("0")` |
| `freq` | The pitch in Hz |
| `octave` | The octave for `n` and `note`. The default is 5 |
| `accelerate` | Makes the pitch glide up while the sound plays, or down with a negative number |
| `detune` | Detunes the oscillators of synths that have it, such as `superpiano` or `supermandolin` |
| `voice` | Changes the tone of synths that have it, such as the pulse width of `supersquare` |
| `metatune` | With 1, samples that contain their own pitch are tuned to it |

Samples play at their own pitch if you do not set one. Synths such as `supersaw` always need `n`, `note` or `freq`, and make no sound without it.

```python
d1 << s("superpiano*4").n("0 3 7 12").octave("<4 5>")

d1 << s("arpy*4").note("c5 e5 g5 c6").accelerate(0.5)
```

### Level and length

| Control | What it does |
|---|---|
| `gain` | The volume. 1 is normal, and small changes make a big difference |
| `amp` | The volume on a linear scale. The default is 0.4 |
| `overgain` | More level on top of `gain` |
| `pan` | The position from 0 (left) to 1 (right) |
| `legato` | The length relative to the event. 1 stops the sound when the next step begins |
| `sustain` | The length in seconds |
| `attack`, `att` | The fade-in at the start of the sound, in seconds |
| `hold` | The time between `attack` and `release`, in seconds |
| `release`, `rel` | The fade-out at the end of the sound, in seconds |
| `decay` | How fast the sound of some synths dies away |

```python
d1 << s("supersaw*4").note("c3").legato(0.5).gain("1 0.8 0.9 0.8").pan("0 0.5 1 0.5")

d1 << s("ho*4").attack(0.05).hold(0.1).release(0.1)
```

### Playing samples

| Control | What it does |
|---|---|
| `speed` | The speed. 2 is twice as fast and an octave higher, and negative numbers play backwards |
| `unit` | How to read `speed`: `r` for a rate, `c` for cycles and `s` for seconds |
| `begin` | Where to start in the sample, from 0 to 1 |
| `end` | Where to stop in the sample, from 0 to 1 |
| `loop` | How many times to repeat the sample |
| `cut` | Sounds with the same number cut each other off, like an open and a closed hi-hat |
| `timescale` | Stretches the time of the sample and keeps its pitch. 2 is twice as long |
| `timescalewin` | The size of the pieces that `timescale` works with |

```python
d1 << s("bev").begin(0.25).end(0.5).speed("<1 -1>")

d1 << s("breaks125").speed(1).unit("c")
```

### Filters

| Control | What it does |
|---|---|
| `cutoff`, `lpf` | Low-pass filter. Takes away what is above this frequency in Hz |
| `resonance`, `lpq` | Emphasis at the edge of the low-pass filter, from 0 to 1 |
| `hcutoff`, `hpf` | High-pass filter. Takes away what is below this frequency in Hz |
| `hresonance`, `hpq` | Emphasis at the edge of the high-pass filter, from 0 to 1 |
| `bandf`, `bpf` | Band-pass filter. Keeps what is around this frequency in Hz |
| `bandq`, `bpq` | How narrow the band-pass filter is |
| `djf` | A filter like on a DJ mixer: low-pass below 0.5 and high-pass above it |
| `vowel` | Makes the sound speak a vowel: `a`, `e`, `i`, `o` or `u` |

```python
d1 << s("supersaw*8").note("c3").lpf(sine.slow(4).range(300, 3000)).lpq(0.3)

d1 << s("drum*4").vowel("a e <i o>")
```

### Modulation

| Control | What it does |
|---|---|
| `tremolorate`, `tremr` | The speed of a tremolo |
| `tremolodepth`, `tremdp` | The depth of the tremolo |
| `phaserrate`, `phasr` | The speed of a phaser |
| `phaserdepth`, `phasdp` | The depth of the phaser |
| `ring` | The amount of ring modulation |
| `ringf` | The frequency of the ring modulation in Hz |
| `ringdf` | How far this frequency slides |
| `fshift` | Shifts all frequencies by this number of Hz |
| `fshiftnote` | Shifts all frequencies by a multiple of the pitch of the note |
| `fshiftphase` | The phase of the frequency shift |

```python
d1 << s("superpwm").note("c3").tremolorate(8).tremolodepth(0.7)

d1 << s("arpy*4").ring(0.5).ringf(300)
```

### Distortion and lo-fi

| Control | What it does |
|---|---|
| `shape` | Distortion from 0 to just below 1. It also gets louder |
| `distort` | A crunchy distortion with many high harmonics |
| `triode` | A distortion like that of a tube |
| `krush` | Adds drive and bass |
| `kcutoff` | The filter frequency of `krush` |
| `crush` | Reduces the bits, from 16 (hardly any change) to 1 (drastic) |
| `coarse` | Reduces the sample rate: 2 is half, 3 a third and so on |
| `squiz` | Between a filter, ring modulation and a pitch shift. Try 2 and its multiples |
| `waveloss` | Drops a percentage of the waves |
| `octer` | Adds an octave above |
| `octersub` | Adds an octave below |
| `octersubsub` | Adds two octaves below |

```python
d1 << s("bd*4").shape(0.4).crush("<16 6 4>")
```

### Spectral effects

| Control | What it does |
|---|---|
| `comb` | Leaves only regular bands of the spectrum, like the teeth of a comb |
| `smear` | Smears the spectrum |
| `scram` | Scrambles the spectrum |
| `binshift` | Shifts and stretches the spectrum |
| `hbrick` | A steep high-pass filter |
| `lbrick` | A steep low-pass filter |
| `freeze` | Holds the spectrum still |
| `real` | Bends the spectrum, together with `imag` |
| `imag` | Bends the spectrum, together with `real` |
| `enhance` | Brings out the strongest harmonics |
| `xsdelay` | Spectral delay: the pattern of the delays across the spectrum |
| `tsdelay` | Spectral delay: the time |

```python
d1 << s("breaks125").comb(0.3).lbrick(0.2)
```

### Reverb, delay and speaker

These are shared by all patterns on the same orbit. The slots `d1` to `d12` each have an orbit of their own.

| Control | What it does |
|---|---|
| `room` | The amount of reverb, from 0 to 1 |
| `size`, `sz` | The length of the reverb, from 0 to 1 |
| `dry` | With 1, the reverb is switched off |
| `delay` | The amount of delay, from 0 to 1 |
| `delaytime`, `delayt` | The time between the echoes, in seconds |
| `delayfeedback`, `delayfb` | How much of each echo goes into the next, from 0 to just below 1 |
| `lock` | With 1, `delaytime` is counted in cycles |
| `leslie` | The amount of a rotating speaker, from 0 to 1 |
| `lrate` | The speed of the speaker. 6.7 is typical for fast and 0.7 for slow |
| `lsize` | The size of its cabinet in meters |

```python
d1 << s("cp*2").room(0.4).size(0.8)

d1 << s("arpy*2").delay(0.5).delaytime("e").delayfeedback(0.5).lock(1)
```

### Routing and timing

| Control | What it does |
|---|---|
| `orbit` | The number of the group that shares effects such as reverb, counted from 0 |
| `channel` | The output channel |
| `nudge` | Moves the sound later by this number of seconds |
| `cps` | The tempo in cycles per second, for everything |

```python
d1 << s("bd*4").cps("<0.5 0.6>")
```

### MIDI

For sounds that SuperDirt passes on to a MIDI device. [MIDI](midi.md) shows how to set one up.

| Control | What it does |
|---|---|
| `midichan` | The channel, counted from 0 |
| `cc` | A control change, as number and value: `"74:100"` |
| `ccn` | The number of a control change |
| `ccv` | Its value, from 0 to 127 |
| `nrpn` | An NRPN, as number and value: `"300:5"` |
| `nrpnn` | The number of an NRPN |
| `val`, `nrpnv` | Its value |
| `progNum`, `prog_num` | Changes the program |
| `midibend` | The pitch bend, from 0 to 16383. 8192 is the middle |
| `miditouch` | The pressure on the whole channel |
| `polyTouch`, `poly_touch` | The pressure on the key of the note, instead of playing it |
| `midicmd` | Sends `start`, `stop`, `continue` or `midiClock` |

```python
d1 << note("c5 e5 g5 e5").s("midi").midichan(1)

d2 << s("midi*16").ccn(74).ccv(sine.range(0, 127).slow(4))
```

### ctrl

`ctrl(name=value, ...)` sets controls of any name, such as the parameters of your own synths.

```python
d1 << s("supersaw").note("c3").ctrl(lpf=800, myparam="0 1")
```

### Synths

What these do depends on the synth.

| Control | What it does |
|---|---|
| `lfo` | How much the filter moves, in `supersquare`, `supersaw`, `superpwm` and `supercomparator` |
| `rate` | The speed of that movement, and the general speed of other synths |
| `semitone` | The distance to the second oscillator of the same four synths, in semitones |
| `pitch1` | Scales the frequency of the filter |
| `pitch2` | The second harmonic of `superchip` |
| `pitch3` | The third harmonic of `superchip` |
| `slide` | A glide of the pitch, in `superchip`, `supernoise` and `superhoover` |
| `velocity` | How hard a key is hit, in `superpiano` and `supervibe` |
| `muffle` | How muffled `superpiano` sounds |
| `stereo` | How wide `superpiano` sounds |
| `perc` | The percussion of `superhammond` |
| `percf` | The harmonic of that percussion, 2 or 3 |
| `vibrato` | The depth of the vibrato of `superhammond` |
| `vrate` | The speed of that vibrato |
| `modamp` | The depth of the tremolo of `supervibe` |
| `modfreq` | The speed of that tremolo |
| `lfofreq` | The speed of the pitch modulation of `superfm` |
| `lfodepth` | The depth of that modulation |
| `feedback` | How much the operators of `superfm` can modulate themselves, as with `mod11` |

```python
d1 << s("supersaw*4").note("c4 ef4 g4 bf4").lfo(0.5).rate(2).semitone(7)
```

`superfm` has six operators, each with its own controls. The first digit is the operator:

| Control | What it does |
|---|---|
| `amp1` to `amp6` | The volume of the operator |
| `ratio1` to `ratio6` | Its frequency as a multiple of the note |
| `detune1` to `detune6` | Its detuning |
| `mod11` to `mod66` | How much it is modulated by the operator of the second digit |
| `eglevel11` to `eglevel64` | The four levels of its envelope |
| `egrate11` to `egrate64` | The four rates of its envelope |

```python
d1 << s("superfm*4").note("0 3 7 10").amp1(1).amp2(0).ratio2(2).mod12("<0.5 1 2>")
```

## Control busses

Most values are fixed when a sound starts. Through a control bus they can change while it plays.

Every control above that can use a bus has two more functions. Those for MIDI cannot. For `lpf` these are `lpfbus(bus, pattern)`, which sends a pattern to the bus with that number, and `lpfrecv(bus)`, which takes the values from a bus that another pattern sends to.

```python
d1 << s("superpwm/2").note("c3").legato(1).lpfbus(1, sine.range(200, 4000).segment(64))

d2 << s("supersaw/2").note("g3").legato(1).lpfrecv(1)
```

This is not possible for controls that SuperDirt needs before the sound starts:
`accelerate`, `begin`, `channel`, `cps`, `cut`, `end`, `gain`, `legato`, `loop`, `midinote`, `n`, `note`, `nudge`, `octave`, `orbit`, `overgain`, `s`, `speed`, `sustain`, `timescale`, `timescalewin`, `unit`, `vowel`.

## mi-UGens

Synths and effects after the modules of Mutable Instruments. They only sound if they are [installed in SuperCollider](https://tidalcycles.org/docs/reference/mi-ugens-installation).

```python
d1 << s("plaits*4").note("c3").engine("<0 3 7>").timbre(0.4).harm(0.3)
```

`engine` only exists as `.engine(...)` and `ctrl(engine=...)`, because `uzupy.engine` is a module.

### lpg, verb, clouds, cloudsblend, rings, ripples

Set several controls of an effect at once. The arguments of each are:

- `lpg(lpgdecay, lpgcolour)`
- `verb(verbwet, verbtime, verbdamp, verbhp)`
- `clouds(cloudspos, cloudssize, cloudsdens, cloudstex)`
- `cloudsblend(cloudswet, cloudsspread, cloudsfb, cloudsrvb)`
- `rings(ringsfreq, ringsstruct, ringsbright, ringsdamp, ringspos)`
- `ripples(ripplescf, ripplesreson, ripplesdrive)`

```python
d1 << s("superpiano*2").note("c5").verb(0.5, 0.7, 0.5, 0.1)
```

All of the controls:

| For | Controls |
|---|---|
| plaits and other synths | `timbre`, `color`, `harm`, `morph`, `level`, `model`, `mode`, `engine` |
| lpg | `lpgdecay`, `lpgcolour` |
| tides | `tidesshape`, `tidessmooth`, `slope`, `shift` |
| mu | `mu` |
| verb | `verbgain`, `verbwet`, `verbtime`, `verbdamp`, `verbhp`, `verbdiff`, `verbfreeze` |
| clouds | `cloudsgain`, `cloudspos`, `cloudssize`, `cloudsdens`, `cloudstex`, `cloudspitch`, `cloudswet`, `cloudsspread`, `cloudsfb`, `cloudsrvb`, `cloudslofi`, `cloudsfreeze`, `cloudsmode` |
| elements | `elementspitch`, `elementsstrength`, `elementscontour`, `elementsbowlevel`, `elementsblowlevel`, `elementsstrikelevel`, `elementsflow`, `elementsmallet`, `elementsbowtimb`, `elementsblowtimb`, `elementsstriketimb`, `elementsgeom`, `elementsbright`, `elementsdamp`, `elementspos`, `elementsspace`, `elementsmodel`, `elementseasteregg` |
| rings | `ringsfreq`, `ringsstruct`, `ringsbright`, `ringsdamp`, `ringspos`, `ringsmodel`, `ringspoly`, `ringsinternal`, `ringseasteregg` |
| ripples | `ripplescf`, `ripplesreson`, `ripplesdrive` |
| warps | `warpstimb`, `warpsfreq`, `warpsvgain`, `warpsalgo`, `warpsosc`, `warpseasteregg` |

## Building blocks

For writing your own transforms. Any function that takes a pattern and returns one can be used as a transform.

```python
def fade(p):
    return p.fast(2).mul(gain(0.8))

d1 << s("bd sn").every(2, fade)
```

### Pattern

`Pattern(query)` is the type of all patterns. `query(begin, end)` returns the list of events between two times. Call a pattern to look at its events, as in `s("bd sn")(0, 1)`.

```python
print(s("bd sn").fast(2)(0, 1))
```

### fmap, filter_values

`fmap(f)` applies a function to every value. `filter_values(test)` keeps only the values that pass a test. The value of a pattern of controls is a dict.

```python
d1 << n(run(8).fmap(lambda x: x * x % 7)).s("arpy")

d1 << s("bd sn hh").filter_values(lambda v: v["s"] != "sn")
```

### combine

`combine(other, f, how="left")` puts two patterns together with a function of both values.

```python
d1 << n(run(4).combine("0 10", max)).s("arpy")
```

### inner_bind, both_bind, squeeze_bind

Turn every value into a pattern with a function, and play these patterns in place of the values. `inner_bind` takes the lengths from the inner patterns, `both_bind` cuts them to those of the outer one, and `squeeze_bind` squeezes a cycle of them into each value.

```python
d1 << s(mini("1 2").squeeze_bind(lambda x: mini("bd sn").fast(x)))
```

### MiniError

The error for a mistake in the mini-notation. Its message marks the position with `^`.

```python
try:
    mini("bd [sn")
except MiniError as e:
    print(e)
```

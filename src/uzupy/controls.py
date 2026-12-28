"""Sound parameters. Use them on their own, room(0.5), or chained, s("bd").room(0.5).

Anything missing here can be sent with .ctrl(name=value), like Tidal's pF "name".
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .core.pattern import Pattern, numbers
from .core.state import Stateful, each
from .mini import as_note, as_number, as_word, mini

_CONVERT = {"word": as_word, "note": as_note, "number": as_number, "int": as_number}
KINDS: dict[str, str] = {}


def _reify(value: Any, kind: str) -> Pattern:
    from .core.pattern import reify

    return mini(value, _CONVERT[kind]) if isinstance(value, str) else reify(value)


def _control(name: str, kind: str = "number") -> Callable[[Any], Pattern]:
    KINDS[name] = kind

    def control(value: Any) -> Pattern:
        return _reify(value, kind).fmap(lambda v: {name: each(v, read)})

    def read(v: Any) -> Any:
        """A pattern may still hold words, as in note(choose("c", "e"))."""
        return _CONVERT[kind](v) if isinstance(v, str) else v

    control.__name__ = control.__qualname__ = name
    control.__doc__ = f"The {name} control."
    return control


def _split_name(word: Any) -> dict:
    """bd:3 means s is bd and n is 3."""
    if isinstance(word, dict):
        return word
    if isinstance(word, Stateful):
        return {"s": word.then(_split_name)}
    name, colon, number = str(word).partition(":")
    if not colon:
        return {"s": name}
    try:
        return {"s": name, "n": as_number(number)}
    except ValueError:
        raise ValueError(f"expected a number after ':': {word}") from None


def s(value: Any) -> Pattern:
    """The name of a sample or synth. "bd:3" also picks the sample number."""
    return _reify(value, "word").fmap(_split_name)


KINDS["s"] = "word"

# Pitch and selection
n = _control("n", "note")
note = _control("note", "note")
freq = _control("freq")
octave = _control("octave", "int")
detune = _control("detune")
metatune = _control("metatune")
voice = _control("voice")
accelerate = _control("accelerate")
# Level and length
gain = _control("gain")
overgain = _control("overgain")
amp = _control("amp")
pan = _control("pan")
attack = _control("attack")
hold = _control("hold")
decay = _control("decay")
release = _control("release")
sustain = _control("sustain")
legato = _control("legato")
# Sample playback
speed = _control("speed")
unit = _control("unit", "word")
begin = _control("begin")
end = _control("end")
loop = _control("loop")
cut = _control("cut", "int")
timescale = _control("timescale")
timescalewin = _control("timescalewin")
# Filters
cutoff = _control("cutoff")
resonance = _control("resonance")
hcutoff = _control("hcutoff")
hresonance = _control("hresonance")
bandf = _control("bandf")
bandq = _control("bandq")
djf = _control("djf")
vowel = _control("vowel", "word")
# Modulation
tremolorate = _control("tremolorate")
tremolodepth = _control("tremolodepth")
phaserrate = _control("phaserrate")
phaserdepth = _control("phaserdepth")
ring = _control("ring")
ringf = _control("ringf")
ringdf = _control("ringdf")
fshift = _control("fshift")
fshiftnote = _control("fshiftnote")
fshiftphase = _control("fshiftphase")
# Distortion and the like
shape = _control("shape")
distort = _control("distort")
triode = _control("triode")
krush = _control("krush")
kcutoff = _control("kcutoff")
octer = _control("octer")
octersub = _control("octersub")
octersubsub = _control("octersubsub")
waveloss = _control("waveloss")
crush = _control("crush")
coarse = _control("coarse")
squiz = _control("squiz")
# Spectral effects
comb = _control("comb")
smear = _control("smear")
scram = _control("scram")
binshift = _control("binshift")
hbrick = _control("hbrick")
lbrick = _control("lbrick")
freeze = _control("freeze")
real = _control("real")
imag = _control("imag")
enhance = _control("enhance")
xsdelay = _control("xsdelay")
tsdelay = _control("tsdelay")
# Synths
semitone = _control("semitone")
lfo = _control("lfo")
rate = _control("rate")
pitch1 = _control("pitch1")
pitch2 = _control("pitch2")
pitch3 = _control("pitch3")
slide = _control("slide")
velocity = _control("velocity")
muffle = _control("muffle")
stereo = _control("stereo")
perc = _control("perc")
percf = _control("percf")
vibrato = _control("vibrato")
vrate = _control("vrate")
modamp = _control("modamp")
modfreq = _control("modfreq")
# superfm. Its six operators have their own controls: amp1, ratio2, mod12, eglevel11 and so on.
feedback = _control("feedback")
lfofreq = _control("lfofreq")
lfodepth = _control("lfodepth")
_OPERATORS = range(1, 7)
_SUPERFM = [
    *(f"{name}{i}" for name in ("amp", "ratio", "detune") for i in _OPERATORS),
    *(f"mod{i}{j}" for i in _OPERATORS for j in _OPERATORS),
    *(f"{name}{i}{stage}" for name in ("eglevel", "egrate") for i in _OPERATORS for stage in range(1, 5)),
]
globals().update((name, _control(name)) for name in _SUPERFM)
# Mutable Instruments (mi-UGens), an add-on that has to be installed in SuperCollider
_MI_NUMBERS = [
    *"timbre color harm morph level lpgdecay lpgcolour tidesshape tidessmooth slope shift mu".split(),
    *(f"verb{x}" for x in "gain wet time damp hp diff".split()),
    *(f"clouds{x}" for x in "gain pos size dens tex pitch wet spread fb rvb lofi".split()),
    *(f"elements{x}" for x in "pitch strength contour bowlevel blowlevel strikelevel flow mallet".split()),
    *(f"elements{x}" for x in "bowtimb blowtimb striketimb geom bright damp pos space".split()),
    *(f"rings{x}" for x in "freq struct bright damp pos model".split()),
    *(f"ripples{x}" for x in "cf reson drive".split()),
    *(f"warps{x}" for x in "timb freq vgain".split()),
]
_MI_INTS = [
    *"model mode engine verbfreeze cloudsfreeze cloudsmode elementsmodel elementseasteregg".split(),
    *"ringspoly ringsinternal ringseasteregg warpsalgo warpsosc warpseasteregg".split(),
]
globals().update((name, _control(name)) for name in _MI_NUMBERS)
globals().update((name, _control(name, "int")) for name in _MI_INTS)
# Effects shared by everything on the same orbit
room = _control("room")
size = _control("size")
dry = _control("dry")
delay = _control("delay")
delaytime = _control("delaytime")
delayfeedback = _control("delayfeedback")
lock = _control("lock")
leslie = _control("leslie")
lrate = _control("lrate")
lsize = _control("lsize")
# Routing and timing
orbit = _control("orbit", "int")
channel = _control("channel", "int")
nudge = _control("nudge")
cps = _control("cps")


def midinote(value: Any) -> Pattern:
    """The pitch as a MIDI note number. 60 is the same as note(0)."""
    return _reify(value, "note").fmap(lambda v: {"note": each(v, lambda x: x - 60)})


KINDS["midinote"] = "note"


def _pair(first: str, second: str, doc: str) -> Callable[[Any], Pattern]:
    def split(v: Any) -> dict:
        if isinstance(v, Stateful):
            return {first: v.then(split)}
        if not isinstance(v, str):
            return {first: v}
        a, colon, b = v.partition(":")
        try:
            return {first: as_number(a), second: as_number(b)} if colon else {first: as_number(a)}
        except ValueError:
            raise ValueError(f"expected two numbers, as in 74:100: {v}") from None

    def pair(value: Any) -> Pattern:
        return _reify(value, "word").fmap(split)

    pair.__doc__ = doc
    return pair


# MIDI, for a sound that SuperDirt passes on to a MIDI device (docs/midi.md)
midichan = _control("midichan")
ccn = _control("ccn")
ccv = _control("ccv")
cc = _pair("ccn", "ccv", """A control change: cc("74:100") sets number 74 to 100.""")
val = _control("val")
nrpn = _pair("nrpn", "val", """An NRPN: nrpn("300:5") sets number 300 to 5.""")
KINDS["nrpn"] = "number"
progNum = _control("progNum")
midibend = _control("midibend")
miditouch = _control("miditouch")
polyTouch = _control("polyTouch")
midicmd = _control("midicmd", "word")
_MIDI = {"midichan", "ccn", "ccv", "val", "nrpn", "progNum", "midibend", "miditouch", "polyTouch", "midicmd"}

ALIASES = {
    "sound": "s",
    "up": "note",
    "lpf": "cutoff",
    "lpq": "resonance",
    "hpf": "hcutoff",
    "hpq": "hresonance",
    "bpf": "bandf",
    "bpq": "bandq",
    "delayfb": "delayfeedback",
    "delayt": "delaytime",
    "sz": "size",
    "att": "attack",
    "rel": "release",
    "tremr": "tremolorate",
    "tremdp": "tremolodepth",
    "phasr": "phaserrate",
    "phasdp": "phaserdepth",
    "nrpnn": "nrpn",
    "nrpnv": "val",
    "prog_num": "progNum",
    "poly_touch": "polyTouch",
}
sound = s
up = note
lpf = cutoff
lpq = resonance
hpf = hcutoff
hpq = hresonance
bpf = bandf
bpq = bandq
delayfb = delayfeedback
delayt = delaytime
sz = size
att = attack
rel = release
tremr = tremolorate
tremdp = tremolodepth
phasr = phaserrate
phasdp = phaserdepth
nrpnn = nrpn
nrpnv = val
prog_num = progNum
poly_touch = polyTouch


# ── Control busses ────────────────────────────────────

# SuperDirt needs these before the sound starts, so they cannot change while it is playing.
_NO_BUS = {
    *"accelerate begin channel cps cut end gain legato loop midinote n note nudge octave orbit overgain".split(),
    *"s speed sustain timescale timescalewin unit vowel".split(),
}


def _send_to_bus(name: str) -> Callable[[Any, Any], Pattern]:
    def send(bus: Any, value: Any) -> Pattern:
        if name in _NO_BUS:
            raise ValueError(f"the control {name} cannot be sent to a bus")
        return globals()[name](value).set(receive(bus))

    receive = _receive_from_bus(name)
    send.__doc__ = f"Sends {name} to a control bus, so that it can change while a sound is playing."
    return send


def _receive_from_bus(name: str) -> Callable[[Any], Pattern]:
    def receive(bus: Any) -> Pattern:
        return numbers(bus).fmap(lambda i: {f"^{name}": int(i)})

    receive.__doc__ = f"Takes {name} from a control bus that another pattern sends to."
    return receive


_BUS_NAMES = {name: ALIASES.get(name, name) for name in (*KINDS, *ALIASES) if ALIASES.get(name, name) not in _MIDI}
BUSSES = {f"{name}bus": _send_to_bus(control) for name, control in _BUS_NAMES.items()}
BUSSES.update(
    (f"{name}recv", _receive_from_bus(control)) for name, control in _BUS_NAMES.items() if control not in _NO_BUS
)
globals().update(BUSSES)

# ── Several controls at once ──────────────────────────


def ctrl(**values: Any) -> Pattern:
    """Sets controls of any name: ctrl(room=0.5, myparam="0 1")"""
    if not values:
        raise TypeError("name the values, as in ctrl(room=0.5)")
    pats = [_named(name)(value) for name, value in values.items()]
    out = pats[0]
    for p in pats[1:]:
        out = out.set(p)
    return out


def _named(name: str) -> Callable[[Any], Pattern]:
    name = ALIASES.get(name, name)
    if name == "s":
        return s
    if name in KINDS:
        return globals()[name]

    def custom(value: Any) -> Pattern:
        from .core.pattern import reify

        return reify(value).fmap(lambda v: {name: v})

    return custom


def _ctrl_method(self: Pattern, **values: Any) -> Pattern:
    """Sets several parameters at once, or parameters specific to your own synths."""
    for name, value in values.items():
        self = self.set(_named(name)(value))
    return self


def _several(name: str, controls: str, **fixed: Any) -> Callable[..., Pattern]:
    names = controls.split()

    def several(*values: Any) -> Pattern:
        if len(values) != len(names):
            raise TypeError(f"{name} needs {len(names)} values: {', '.join(names)}")
        return ctrl(**fixed, **dict(zip(names, values)))

    several.__doc__ = f"Sets {', '.join(names)}."
    return several


lpg = _several("lpg", "lpgdecay lpgcolour")
verb = _several("verb", "verbwet verbtime verbdamp verbhp", verbgain=1)
clouds = _several("clouds", "cloudspos cloudssize cloudsdens cloudstex", cloudsgain=1)
cloudsblend = _several("cloudsblend", "cloudswet cloudsspread cloudsfb cloudsrvb", cloudsgain=1)
rings = _several("rings", "ringsfreq ringsstruct ringsbright ringsdamp ringspos")
ripples = _several("ripples", "ripplescf ripplesreson ripplesdrive")


def grain(start: Any, length: Any = None) -> Pattern:
    """Plays a piece of a sample, from start on and as long as length: grain(0.2, 0.3).

    grain("0.2:0.3") gives the start and the end instead. Tidal's grain'.
    """
    if length is not None:
        return begin(start).set(end(numbers(start).combine(numbers(length), lambda a, b: a + b, "both")))
    return _reify(start, "word").fmap(_begin_and_end)


def _begin_and_end(word: Any) -> dict:
    places = str(word).split(":")
    try:
        if len(places) > 2:
            raise ValueError
        return {name: as_number(place) for name, place in zip(("begin", "end"), places)}
    except ValueError:
        raise ValueError(f'write grain(0.2, 0.3) or the start and the end as in grain("0.2:0.5"): {word}') from None


_SEVERAL = ["lpg", "verb", "clouds", "cloudsblend", "rings", "ripples", "cc", "grain"]


def _install_methods() -> None:
    for name in (*KINDS, *ALIASES, *BUSSES, *_SEVERAL):
        make = globals()[name]
        assert not hasattr(Pattern, name), f"{name} is already a method"

        def method(self: Pattern, *values: Any, _make=make) -> Pattern:
            return self.set(_make(*values))

        method.__name__, method.__doc__ = name, make.__doc__
        setattr(Pattern, name, method)
    Pattern.ctrl = _ctrl_method


_install_methods()

# engine(...) would hide the module of that name. Use .engine(...) or ctrl(engine=...).
__all__ = [name for name in (*KINDS, *ALIASES, *BUSSES, *_SEVERAL, "ctrl") if name != "engine"]

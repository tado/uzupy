"""Sound parameters. Use them on their own, room(0.5), or chained, s("bd").room(0.5).

Anything missing here can be sent with .ctrl(name=value), like Tidal's pF "name".
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .core.pattern import Pattern
from .mini import as_note, as_number, as_word, mini

_CONVERT = {"word": as_word, "note": as_note, "number": as_number, "int": as_number}
KINDS: dict[str, str] = {}


def _reify(value: Any, kind: str) -> Pattern:
    from .core.pattern import reify

    return mini(value, _CONVERT[kind]) if isinstance(value, str) else reify(value)


def _control(name: str, kind: str = "number") -> Callable[[Any], Pattern]:
    KINDS[name] = kind
    convert = _CONVERT[kind]

    def control(value: Any) -> Pattern:
        # A pattern may still hold words, as in note(choose("c", "e")).
        return _reify(value, kind).fmap(lambda v: {name: convert(v) if isinstance(v, str) else v})

    control.__name__ = control.__qualname__ = name
    control.__doc__ = f"The {name} control."
    return control


def _split_name(word: Any) -> dict:
    """bd:3 means s is bd and n is 3."""
    if isinstance(word, dict):
        return word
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
octave = _control("octave", "int")
detune = _control("detune")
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
# Filters
cutoff = _control("cutoff")
resonance = _control("resonance")
hcutoff = _control("hcutoff")
hresonance = _control("hresonance")
bandf = _control("bandf")
bandq = _control("bandq")
djf = _control("djf")
vowel = _control("vowel", "word")
# Distortion and the like
shape = _control("shape")
distort = _control("distort")
crush = _control("crush")
coarse = _control("coarse")
squiz = _control("squiz")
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


def _install_methods() -> None:
    for name in (*KINDS, *ALIASES):
        make = globals()[name]

        def method(self: Pattern, value: Any, _make=make) -> Pattern:
            return self.set(_make(value))

        method.__name__, method.__doc__ = name, make.__doc__
        setattr(Pattern, name, method)
    Pattern.ctrl = _ctrl_method


_install_methods()

__all__ = [*KINDS, *ALIASES, "ctrl"]

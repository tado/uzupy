"""uzupy: live coding in Python, in the style of TidalCycles and Strudel."""

from . import controls as _controls
from . import engine as _engine_module
from . import transforms as _transforms
from .controls import *  # noqa: F403
from .core.pattern import Pattern, cat, pure, seq, silence, stack, timecat
from .core.signal import cosine, irand, isaw, rand, saw, signal, sine, square, tri
from .engine import *  # noqa: F403
from .mini import MiniError, mini
from .scales import scale
from .transforms import *  # noqa: F403

__version__ = "0.2.0"

__all__ = [
    *_controls.__all__,
    *_transforms.__all__,
    *_engine_module.__all__,
    "MiniError", "Pattern", "cat", "cosine", "irand", "isaw", "mini", "pure", "rand",
    "saw", "scale", "seq", "signal", "silence", "sine", "square", "stack", "timecat", "tri",
]

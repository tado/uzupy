"""Uzu language for live coding algorithmic patterns in Python."""

from . import controls as _controls
from . import engine as _engine_module
from . import transforms as _transforms
from . import transitions as _transitions
from .controls import *  # noqa: F403
from .core import signal as _signals
from .core import state as _state
from .core.pattern import Pattern, cat, pure, run, seq, silence, stack, timecat
from .core.signal import *  # noqa: F403
from .core.state import *  # noqa: F403
from .draw import draw_line
from .engine import *  # noqa: F403
from .library import (
    accumulation, alteration, composition, concatenation, conditions, harmony, performance, randomness, sampling, timing,
)
from .library.accumulation import *  # noqa: F403
from .library.alteration import *  # noqa: F403
from .library.composition import *  # noqa: F403
from .library.concatenation import *  # noqa: F403
from .library.conditions import *  # noqa: F403
from .library.harmony import *  # noqa: F403
from .library.performance import *  # noqa: F403
from .library.randomness import *  # noqa: F403
from .library.sampling import *  # noqa: F403
from .library.timing import *  # noqa: F403
from .mini import MiniError, mini
from .transforms import *  # noqa: F403
from .transitions import *  # noqa: F403

__version__ = "0.6.2"

__all__ = [
    *_controls.__all__,
    *_transforms.__all__,
    *_transitions.__all__,
    *_engine_module.__all__,
    *_signals.__all__,
    *_state.__all__,
    *(
        name
        for module in (
            accumulation, alteration, composition, concatenation, conditions, harmony, performance, randomness,
            sampling, timing,
        )
        for name in module.__all__
    ),
    "MiniError", "Pattern", "cat", "draw_line", "mini", "pure", "run", "seq", "silence", "stack", "timecat",
]

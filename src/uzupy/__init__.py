"""Uzu language for live coding algorithmic patterns in Python."""

from . import controls as _controls
from . import engine as _engine_module
from . import transforms as _transforms
from . import transitions as _transitions
from .core import signal as _signals
from .core import state as _state
from .controls import *  # noqa: F403
from .core.pattern import Pattern, cat, pure, run, seq, silence, stack, timecat
from .core.signal import *  # noqa: F403
from .core.state import *  # noqa: F403
from .draw import draw_line
from .engine import *  # noqa: F403
from .mini import MiniError, mini
from .scales import scale
from .transforms import *  # noqa: F403
from .transitions import *  # noqa: F403

__version__ = "0.2.0"

__all__ = [
    *_controls.__all__,
    *_transforms.__all__,
    *_transitions.__all__,
    *_engine_module.__all__,
    *_signals.__all__,
    *_state.__all__,
    "MiniError", "Pattern", "cat", "draw_line", "mini", "pure", "run", "scale", "seq", "silence", "stack", "timecat",
]

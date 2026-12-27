"""The settings of a folder, in the pyproject.toml that uv has made there.

    [tool.uzupy]
    link = true
    beats_per_cycle = 3
"""

import math
import tomllib
from pathlib import Path
from typing import NamedTuple

from .clock import BEATS


class Settings(NamedTuple):
    link: bool = False  # whether Ableton Link is on from the start
    beats_per_cycle: float = BEATS


def read() -> Settings:
    """Raises ValueError if there is a mistake in the settings."""
    folder = Path.cwd()
    files = (place / "pyproject.toml" for place in (folder, *folder.parents))
    file = next((f for f in files if f.is_file()), None)  # the nearest one, as uv does
    if file is None:
        return Settings()
    table = tomllib.loads(file.read_text(encoding="utf-8")).get("tool", {}).get("uzupy", {})
    if not isinstance(table, dict) or table.keys() - set(Settings._fields):
        raise ValueError(f"[tool.uzupy] in {file} can only have the settings {' and '.join(Settings._fields)}")
    settings = Settings(**table)
    if not isinstance(settings.link, bool):
        raise ValueError(f"link in {file} must be true or false: {settings.link!r}")
    beats = settings.beats_per_cycle
    if isinstance(beats, bool) or not isinstance(beats, (int, float)) or not 0 < beats < math.inf:
        raise ValueError(f"beats_per_cycle in {file} must be a number greater than 0: {beats!r}")
    return settings

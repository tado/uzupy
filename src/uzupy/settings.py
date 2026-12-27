"""The settings of a folder, in the pyproject.toml that uv has made there.

    [tool.uzupy]
    link = false
"""

import tomllib
from pathlib import Path


def link() -> bool:
    """Whether Ableton Link is on from the start, which it is by default. Raises ValueError if there is a mistake in the settings."""
    folder = Path.cwd()
    files = (place / "pyproject.toml" for place in (folder, *folder.parents))
    file = next((f for f in files if f.is_file()), None)  # the nearest one, as uv does
    if file is None:
        return True
    settings = tomllib.loads(file.read_text(encoding="utf-8")).get("tool", {}).get("uzupy", {})
    if not isinstance(settings, dict) or settings.keys() - {"link"}:
        raise ValueError(f"[tool.uzupy] in {file} can only have the setting link")
    if not isinstance(value := settings.get("link", True), bool):
        raise ValueError(f"link in {file} must be true or false: {value!r}")
    return value

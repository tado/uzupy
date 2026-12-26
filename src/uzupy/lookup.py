"""Finding things by name, with help for typing mistakes."""

from collections.abc import Mapping
from difflib import get_close_matches
from typing import Any


def look_up(table: Mapping[str, Any], name: Any, what: str) -> Any:
    if name in table:
        return table[name]
    close = get_close_matches(str(name), table, n=3)
    raise ValueError(f"there is no {what} called {name}" + (f". Did you mean {' or '.join(close)}?" if close else ""))

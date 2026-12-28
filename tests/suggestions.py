"""Writes the suggestions of the VS Code extension: the functions and controls with a description and examples.

    uv run python -m tests.suggestions

The descriptions and examples come from docs/reference.md, and the arguments from the code.
Left out are the busses and the numbered controls of superfm, which would hide the others.
"""

import inspect
import json
import re
from pathlib import Path

import uzupy
from uzupy import Pattern, controls
from uzupy.engine import Slot

ROOT = Path(__file__).parent.parent
TARGET = ROOT / "src" / "uzupy" / "vscode" / "suggestions.json"
DOCS = "https://github.com/tado/uzupy/blob/main/docs/"
SLOTS = [f"d{i}" for i in range(1, 17)]


def sections(reference):
    """The heading, the text and the examples of everything under ###, and of mi-UGens."""
    for part in re.split(r"^##+ ", reference, flags=re.M)[1:]:
        heading, body = part.split("\n", 1)
        text = body.split("```")[0].strip()
        examples = [
            block.strip("\n")
            for code in re.findall(r"```python\n(.*?)```", body, re.S)
            for block in re.split(r"\n\s*\n", code)
        ]
        yield heading, body, text, examples


def described(reference):
    """Every name in the reference with what it is, its text, its examples and the heading it is under."""
    for heading, body, text, examples in sections(reference):
        if heading == "d1 to d16":
            for name in (*SLOTS, "silence"):
                yield name, "function", text, examples, heading
            continue
        if re.fullmatch(r"[a-z]\w*(, \w+)*", heading):
            names = heading.split(", ")
            for name in names:
                yield name, "function", text, mentioning([name], examples) or examples[:1], heading
        for cell, meaning in re.findall(r"^\| (`\w+`(?:, `\w+`)*) \| (.*) \|$", body, re.M):
            names = re.findall(r"\w+", cell)
            for name in names:
                same = [f"`{other}`" for other in names if other != name]
                also = f" The same as {' and '.join(same)}." if same else ""
                yield name, "control", meaning.rstrip(".") + "." + also, mentioning(names, examples), heading
        for effect, cell in re.findall(r"^\| ([^`|]+) \| (`\w+`(?:, `\w+`)*) \|$", body, re.M):
            for name in re.findall(r"\w+", cell):
                yield name, "add-on", f"A control of {effect} (mi-UGens).", [], "mi-UGens"


def mentioning(names, examples):
    word = re.compile(rf"\b(?:{'|'.join(names)})\b")
    return [example for example in examples if word.search(example)][:3]


def arguments(f, bound):
    """The arguments as they are shown, and as a snippet in which Tab goes from one to the next."""
    shown, stops = [], []
    for i, a in enumerate(list(inspect.signature(f).parameters.values())[1 if bound else 0:]):
        if a.name.startswith("_"):
            continue
        if a.kind is a.VAR_KEYWORD:
            shown.append("name=value")
            stops.append("${%d:name}=${%d:value}" % (len(stops) + 1, len(stops) + 2))
        elif a.default is not a.empty:
            shown.append(f"{a.name}={a.default!r}")
        else:
            shown.append(("*" if a.kind is a.VAR_POSITIONAL else "") + a.name)
            stop = "${%d:%s}" % (len(stops) + 1, a.name)
            stops.append(f'"{stop}"' if a.name == "name" or a.annotation == "str" else stop)
    if shown and not stops:
        stops = ["$1"]
    return ", ".join(shown), ", ".join(stops)


def forms(name, heading):
    """How to write a name: on its own, as a method of a pattern, or as a method of a slot such as d1."""
    if hasattr(Slot, name) and (heading == "d1 to d16" or not hasattr(uzupy, name)):
        return {"signature": f"{name}()", "slot": f"{name}()"}
    method, own = getattr(Pattern, name, None), getattr(uzupy, name, None)
    several = re.fullmatch(r"Sets (\w+(?:, \w+)+)\.", own.__doc__ or "") if name in controls._SEVERAL else None
    if several:
        shown = several[1]
        stops = ", ".join("${%d:%s}" % (i, a) for i, a in enumerate(shown.split(", "), 1))
    elif name in {*controls.KINDS, *controls.ALIASES, *controls._SEVERAL}:
        text = name in ("cc", "nrpn") or controls.KINDS[controls.ALIASES.get(name, name)] == "word"
        shown, stops = "value", '"${1:value}"' if text else "${1:value}"
    elif method:
        shown, stops = arguments(method, bound=True)
    elif inspect.isfunction(own):
        shown, stops = arguments(own, bound=False)
    else:
        shown, stops = None, None
    result = {"signature": name if shown is None else f"{name}({shown})"}
    if name in uzupy.__all__:
        result["function"] = f"{name}({stops})" if inspect.isfunction(own) else name
    if method:
        result["method"] = f"{name}({stops})"
    return result


def links(text):
    """Links that also work outside of docs/reference.md."""
    text = re.sub(r"\]\(#", f"]({DOCS}reference.md#", text)
    return re.sub(r"\]\((?!https?:)", f"]({DOCS}", text)


def generate():
    reference = (ROOT / "docs" / "reference.md").read_text(encoding="utf-8")
    lines = []
    for name, kind, text, examples, heading in described(reference):
        anchor = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        entry = {
            "name": name, "kind": kind, **forms(name, heading), "text": links(text), "examples": examples,
            "link": f"{DOCS}reference.md#{anchor}",
        }
        lines.append(json.dumps(entry, ensure_ascii=False))
    return "[\n" + ",\n".join(lines) + "\n]\n"


if __name__ == "__main__":
    TARGET.write_text(generate(), encoding="utf-8")
    print(f"Wrote {TARGET.relative_to(ROOT)}")

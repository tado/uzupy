"""Writes the suggestions of the VS Code extension: the functions and controls with a description and examples.

    uv run python -m tests.suggestions

The descriptions and examples come from docs/reference.md, and the arguments from the code.
Left out are the busses and the numbered controls of superfm, which would hide the others.
"""

import ast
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
WIDTH = 31  # VS Code does not wrap code in the description. This many characters fit with a font size of 17.
INDENT = " " * 2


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


def narrow(example):
    """Breaks lines that are wider than the description, in the way the README writes longer patterns."""
    lines = example.split("\n")
    for statement in reversed(ast.parse(example).body):
        own = slice(statement.lineno - 1, statement.end_lineno)
        value = getattr(statement, "value", None)
        if value is None or all(len(line) <= WIDTH for line in lines[own]):
            continue
        layout, start = Layout(example), lines[own][0][: value.col_offset]
        if isinstance(value, ast.BinOp):  # d1 << ...
            start = layout.fit(value.left, len(" << ("), "") + " << "
            value = value.right
        lines[own] = (start + layout.fit(value, len(start.split("\n")[-1]), "")).split("\n")
    result = "\n".join(lines)
    assert ast.dump(ast.parse(result)) == ast.dump(ast.parse(example)), example
    return result


class Layout:
    """Writes an expression over several lines if it does not fit into one."""

    def __init__(self, code):
        self.code = code

    def text(self, node):
        return ast.get_source_segment(self.code, node)

    def fit(self, node, column, indent, bracketed=False):
        """The code for a node that begins at a column. Lines can only be broken freely inside brackets."""
        flat = self.text(node)
        if column + len(flat) <= WIDTH:
            return flat
        # Breaking the line before a single text, as in s("bd"), would gain nothing.
        single = isinstance(node, ast.Call) and [type(value) for _, value in self.items(node)] == [ast.Constant]
        if single or isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if bracketed:
                return self.chain(node, indent) if isinstance(node.func, ast.Attribute) else flat
            inner = indent + INDENT
            return f"(\n{inner}{self.fit(node, len(inner), inner, True)}\n{indent})"
        if isinstance(node, ast.Call):
            return self.text(node.func) + self.brackets("()", self.items(node), indent)
        if isinstance(node, ast.Dict):
            return self.brackets("{}", [(f"{self.text(k)}: ", v) for k, v in zip(node.keys, node.values)], indent)
        if isinstance(node, (ast.Tuple, ast.List)):
            return self.brackets("()" if isinstance(node, ast.Tuple) else "[]", [("", v) for v in node.elts], indent)
        if isinstance(node, ast.Lambda) and bracketed:
            start = flat[: node.body.col_offset - node.col_offset]
            return start + self.fit(node.body, column + len(start), indent, True)
        return flat

    def chain(self, node, indent):
        """One method per line, as in s("bd").fast(2). A name stays with its first method, as in sine.slow(2)."""
        calls = []
        while isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            calls.insert(0, node)
            node = node.func.value
        parts = [self.fit(node, len(indent), indent, True)]
        for call in calls:
            name = f".{call.func.attr}"
            items = ", ".join(start + self.text(value) for start, value in self.items(call))
            fits = len(indent) + len(name) + len(items) + 2 <= WIDTH
            parts.append(name + (f"({items})" if fits else self.brackets("()", self.items(call), indent)))
        if isinstance(node, ast.Name) and len(indent + parts[0] + parts[1]) <= WIDTH:
            parts[:2] = [parts[0] + parts[1]]
        return f"\n{indent}".join(parts)

    def items(self, call):
        return [("", a) for a in call.args] + [(f"{k.arg}=", k.value) for k in call.keywords]

    def brackets(self, pair, items, indent):
        """The items in one line of their own, or else each in a line of its own."""
        inner = indent + INDENT
        line = ", ".join(start + self.text(value) for start, value in items)
        if len(inner + line) > WIDTH:
            line = f",\n{inner}".join(
                start + self.fit(value, len(inner + start), inner, True) for start, value in items
            )
        return f"{pair[0]}\n{inner}{line}\n{indent}{pair[1]}"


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
    elif name in {*controls.KINDS, *controls.ALIASES, "cc"}:
        text = name in ("cc", "nrpn") or controls.KINDS[controls.ALIASES.get(name, name)] == "word"
        shown, stops = "value", '"${1:value}"' if text else "${1:value}"
    elif method and name not in controls._SEVERAL:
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
            "name": name,
            "kind": kind,
            **forms(name, heading),
            "text": links(text),
            "examples": [narrow(example) for example in examples],
            "link": f"{DOCS}reference.md#{anchor}",
        }
        lines.append(json.dumps(entry, ensure_ascii=False))
    return "[\n" + ",\n".join(lines) + "\n]\n"


if __name__ == "__main__":
    TARGET.write_text(generate(), encoding="utf-8")
    print(f"Wrote {TARGET.relative_to(ROOT)}")

"""Regenerates the expected results from the installed Tidal.

    uv run python -m tests.golden.generate

Needs ghci and the tidal package (it makes no sound). Not needed just to run the tests.
"""

import json
import subprocess
from pathlib import Path

from .cases import CYCLES, EXPR, MINI, NOTES, NUMBERS

OUT = Path(__file__).with_name("tidal.json")
HEADER = r"""
:set -XOverloadedStrings
import Prelude hiding ((<*), (*>))
import Sound.Tidal.Context
import Data.Ratio
import qualified Sound.Tidal.Chords as Chords
import qualified Sound.Tidal.Transition as T
import qualified Data.Map as M
:{
let r x = show (numerator x) ++ "/" ++ show (denominator x)
    sp (Arc a b) = r a ++ ">" ++ r b
    num x = "f" ++ show (x :: Double)
    val (VF x) = num x
    val (VN x) = num (unNote x)
    val (VI x) = num (fromIntegral x)
    val (VR x) = num (fromRational x)
    val (VS x) = 's' : x
    val x = '?' : show x
    out k f p = mapM_ (\e -> putStrLn (concat ["EV\t", k, "\t", maybe "-" sp (whole e), "\t", sp (part e), "\t", f (value e)])) (queryArc p (Arc 0 CYCLES))
    outC k p = out k (\m -> concatMap (\(a, b) -> a ++ "=" ++ val b ++ "\t") (M.toAscList m)) (p :: ControlPattern)
    outD k p = out k num (p :: Pattern Double)
    outS k p = out k ('s' :) (p :: Pattern String)
    outN k p = out k (num . unNote) (p :: Pattern Note)
    outB k p = out k show (p :: Pattern Bool)
    outR k p = out k (num . fromRational) (p :: Pattern Rational)
    -- Asks for 1/16 of a cycle at a time, for patterns that change with every query.
    ticks p = Sound.Tidal.Context.pattern $ \st -> concat [query p st {arc = Arc (i / 16) ((i + 1) / 16)} | i <- map fromIntegral [floor (16 * start (arc st)) .. ceiling (16 * stop (arc st)) - 1 :: Int]]
    new = s "arpy*8" # n "0 .. 7" # room 0.8 # cut 4 # speed 2
    old = s "bd(3,8) <sn cp>" # n 4 # gain 0.5 # cut 1 # crush 4
:}
""".replace("CYCLES", str(CYCLES))


def atom(text):
    if text in ("True", "False"):
        return text == "True"
    return float(text[1:]) if text[0] == "f" else text[1:]


def main():
    lines = [f'outS "mini {i}" "{m}"' for i, m in enumerate(MINI)]
    lines += [f'outD "number {i}" "{m}"' for i, m in enumerate(NUMBERS)]
    lines += [f'outN "note {i}" "{m}"' for i, m in enumerate(NOTES)]
    lines += [f'out{kind} "expr {i}" ({code})' for i, (code, kind, _) in enumerate(EXPR)]
    tables = [
        rf'mapM_ (\(n, x) -> putStrLn (concat ["{kind}\t", n, "\t", show x])) ({table} :: [(String, [Double])])'
        for kind, table in (("SCALE", "scaleTable"), ("CHORD", "Chords.chordTable"))
    ]
    run = subprocess.run(
        ["ghci", "-v0", "-ignore-dot-ghci", "-package", "tidal", "-package", "tidal-core"],
        input=HEADER + "\n".join([*lines, *tables]) + "\n", capture_output=True, text=True, timeout=100,
    )
    latest = subprocess.run(["ghc-pkg", "latest", "tidal"], capture_output=True, text=True)
    data, scales, chords, version = {}, {}, {}, latest.stdout.strip().removeprefix("tidal-")
    for line in run.stdout.splitlines():
        head, *rest = line.split("\t")
        if head == "EV":
            key, whole, part, *values = rest
            if key.startswith("expr") and EXPR[int(key.split()[1])][1] == "C":
                value = {k: atom(v) for k, v in (x.split("=", 1) for x in values if x)}
            else:
                value = atom(values[0])
            data.setdefault(key, []).append([whole, part, value])
        elif head == "SCALE":
            scales[rest[0]] = json.loads(rest[1])
        elif head == "CHORD":
            chords[rest[0]] = json.loads(rest[1])
    if run.stderr:
        print(run.stderr[:3000])
    result = {"tidal": version, "cycles": CYCLES, "scales": scales, "chords": chords, "events": data}
    OUT.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    print(f"Tidal {version}: {len(data)} of {len(lines)} cases have events -> {OUT.name}")


if __name__ == "__main__":
    main()

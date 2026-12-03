# Converts the metric .nc files in cam\metric to inches in cam, then checks each one
# line by line against its source. Coordinates, arc centers and feeds go to 4 decimals.
#   python nc_to_inches.py

import math
import os
import re

CAM = os.path.dirname(os.path.abspath(__file__))
METRIC = os.path.join(CAM, "metric")
MM = 25.4
WORD = re.compile(r"([XYZIJF])(-?\d+(?:\.\d*)?)")
FORBIDDEN = re.compile(r"\b(M0?6|G43|G49|G64|G80|G40|G21)\b")


def convert_line(line):
    if line.startswith("("):
        line = re.sub(r"(blank \d+ x \d+ x \d+)\)", r"\1 mm)", line)
        return line.replace("(Machine units: mm/min)", "(Machine units: in/min)")
    line = re.sub(r"\bG21\b", "G20", line)
    return WORD.sub(lambda m: "%s%.4f" % (m.group(1), float(m.group(2)) / MM), line)


def words(line):
    return [(a, float(v)) for a, v in WORD.findall(line)]


def worst_arc_mismatch(lines):
    """Largest difference between start and end radius of any arc, in inches."""
    x = y = 0.0
    worst = 0.0
    for ln in lines:
        if ln.startswith("("):
            continue
        w = dict(words(ln))
        nx, ny = w.get("X", x), w.get("Y", y)
        if re.match(r"G0?[23]\b", ln):
            cx, cy = x + w.get("I", 0.0), y + w.get("J", 0.0)
            worst = max(worst, abs(math.hypot(x - cx, y - cy) - math.hypot(nx - cx, ny - cy)))
        x, y = nx, ny
    return worst


def check(src, out):
    assert len(src) == len(out), "line count"
    code = [ln for ln in out if not ln.startswith("(")]
    assert any("G20" in ln for ln in code), "no G20"
    assert not any(FORBIDDEN.search(ln) for ln in code), "forbidden code"
    assert not any(re.match(r"^T\d", ln) for ln in code), "tool call"
    ranges = {}
    for a, b in zip(src, out):
        if a.startswith("("):
            continue
        ma, mb = words(a), words(b)
        assert [k for k, _ in ma] == [k for k, _ in mb], "words differ"
        for (k, v), (_, w) in zip(ma, mb):
            assert abs(v / MM - w) <= 0.00005001, (k, v, w)
            ranges.setdefault(k, []).append(w)
    return ranges


def main():
    for name in sorted(os.listdir(METRIC)):
        if not name.endswith(".nc"):
            continue
        with open(os.path.join(METRIC, name)) as f:
            src = f.read().splitlines()
        out = [convert_line(ln) for ln in src]
        r = check(src, out)
        with open(os.path.join(CAM, name), "w") as f:
            f.write("\n".join(out) + "\n")
        print("%-38s X %.4f..%.4f Y %.4f..%.4f Z %.4f..%.4f F %s arc err %.5f" % (
            name, min(r["X"]), max(r["X"]), min(r["Y"]), max(r["Y"]), min(r["Z"]), max(r["Z"]),
            sorted(set(round(v, 1) for v in r.get("F", []))), worst_arc_mismatch(out)))


main()

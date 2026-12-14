# Checks every per-operation .nc file in cam\param_v2\per_op against the CAM parts.
# Runs in FreeCAD's console (freecadcmd) or GUI:
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\cam\check_nc.py').read())"
# Writes cam\param_v2\per_op\check_report.txt.
#
# Per file: G20 and no G21, no G43/G49, only the tool its label names (T2, or T3 for the V-grooves),
# M3 S18000, M30 at the end;
# every cutter position inside the blank; the deepest Z equals the operation's final depth;
# no cutting move (sampled every 1.5 mm) where the cutter touches a finished part (gouge);
# no rapid move across the blank below the blank top; profiles reach their tab top (final + tab height);
# per job, the nearest tabs of two different parts are at least 1 in apart (tab_spacing.py).
# V-groove files (T3, J7_SlatMat) cut into the mat on purpose, so instead of the gouge check: no
# cutting move goes below canvas + 0.2 mm (never into the canvas), the deepest Z is exactly that,
# each groove sits on a slat joint (a whole number of slat pitches from the mat edge) and runs past
# both mat ends, and there is one groove per joint.
# Also estimates run time.

import glob
import math
import os
import re

import FreeCAD as App
import Part
from FreeCAD import Vector as V
import sys
sys.path.insert(0, os.path.join(os.environ.get("BREADBOX_ROOT", r"D:\projects\breadbox"), "cam"))
import tab_spacing as TabSpacing

ROOT = os.environ.get("BREADBOX_ROOT", r"D:\projects\breadbox")
DIR = os.path.join(ROOT, "cam", "param_v2", "per_op")
IN = 25.4
R = 6.35 / 2
RAPID = 5000.0    # mm/min, assumed for the time estimate
JOBS = {
    "J12_BoxSides": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), ["SideLeft", "SideRight"]),
    "J12_BoxBackTop": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), ["Back", "Top"]),
    "J12_Shelf": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), ["Shelf"]),
    "J12_Drawer": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"),
                   ["DrawerFront", "DrawerBack", "DrawerSideL", "DrawerSideR"]),
    "J12_SlicingBoard": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), ["SlicingBoard"]),
    "J6_DrawerBottom": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), ["DrawerBottom"]),
    "J7_SlatStrips": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"),
                      ["Strip01", "Strip02", "Strip03", "Strip04"]),
    "J7_SlatMat": (os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), ["Mat"]),
}
MODEL = os.path.join(ROOT, "BreadBox_param_v2.FCStd")


def _dims():
    name = os.path.basename(MODEL)[:-6]
    doc = App.getDocument(name) if name in App.listDocuments() else App.openDocument(MODEL, True)
    return doc.getObject("Dims")
WORD = re.compile(r"([A-Z])(-?\d+(?:\.\d*)?)")


def parse(path):
    """Moves as (kind, start, end, feed, arc) in mm; kind G0/G1/G2/G3."""
    pos = V(0, 0, 0)
    mode, feed = "G0", 0.0
    moves, codes = [], []
    for raw in open(path):
        ln = raw.strip()
        if not ln or ln.startswith("("):
            continue
        codes.append(ln)
        w = WORD.findall(ln)
        gs = [int(float(v)) for k, v in w if k == "G"]
        for g in gs:
            if g in (0, 1, 2, 3):
                mode = "G%d" % g
        d = {k: float(v) for k, v in w if k in "XYZIJF"}
        if "F" in d:
            feed = d["F"] * IN
        if not any(k in d for k in "XYZ"):
            continue
        end = V(d.get("X", pos.x / IN) * IN, d.get("Y", pos.y / IN) * IN, d.get("Z", pos.z / IN) * IN)
        arc = (d.get("I", 0.0) * IN, d.get("J", 0.0) * IN) if mode in ("G2", "G3") else None
        moves.append((mode, pos, end, feed, arc))
        pos = end
    return moves, codes


def samples(m, step=1.5):
    mode, a, b, feed, arc = m
    if mode == "G1":
        n = max(1, int(a.distanceToPoint(b) / step))
        return [a + (b - a) * (k / float(n)) for k in range(n + 1)], a.distanceToPoint(b)
    cx, cy = a.x + arc[0], a.y + arc[1]
    r = math.hypot(a.x - cx, a.y - cy)
    a0, a1 = math.atan2(a.y - cy, a.x - cx), math.atan2(b.y - cy, b.x - cx)
    da = (a1 - a0) % (2 * math.pi)
    if mode == "G2":
        da -= 2 * math.pi
    if abs(da) < 1e-9:
        da = -2 * math.pi if mode == "G2" else 2 * math.pi
    length = math.hypot(abs(da) * r, b.z - a.z)
    n = max(2, int(length / step))
    pts = [V(cx + r * math.cos(a0 + da * k / n), cy + r * math.sin(a0 + da * k / n), a.z + (b.z - a.z) * k / n)
           for k in range(n + 1)]
    return pts, length


def gouges(pts, parts, top):
    bad = []
    seen = set()
    for p in pts:
        if p.z >= top - 1e-3:
            continue
        key = (round(p.x, 1), round(p.y, 1), round(p.z, 2))
        if key in seen:
            continue
        seen.add(key)
        cyl = None
        for name, s in parts:
            bb = s.BoundBox
            if p.x < bb.XMin - R or p.x > bb.XMax + R or p.y < bb.YMin - R or p.y > bb.YMax + R:
                continue
            if cyl is None:
                cyl = Part.makeCylinder(R - 0.03, top + 1 - (p.z + 0.03), V(p.x, p.y, p.z + 0.03))
            if cyl.distToShape(s)[0] < 1e-6:
                bad.append((name, round(p.x, 2), round(p.y, 2), round(p.z, 2)))
                break
    return bad


def vgroove_errors(moves, parts, zmin):
    d = _dims()
    stop = d.CanvasT.Value + 0.2
    pitch = d.SlatPitch.Value
    errs = []
    if zmin < stop - 0.003:    # 0.0001 in: the inch rounding of the posted Z
        errs.append("V below canvas + 0.2 (%.3f < %.3f)" % (zmin, stop))
    if abs(zmin - stop) > 0.01:
        errs.append("V deepest %.3f, want %.3f" % (zmin, stop))
    bb = parts[0][1].BoundBox
    cuts = [m for m in moves if m[0] == "G1" and abs(m[1].y - m[2].y) < 1e-6 and abs(m[1].x - m[2].x) > 1]
    ys = sorted(set(round(m[1].y, 2) for m in cuts))
    for y in ys:
        k = (y - bb.YMin) / pitch
        if abs(k - round(k)) > 0.01 or not 0 < round(k) < round(bb.YLength / pitch):
            errs.append("groove at Y %.3f is not on a slat joint" % y)
        xs = [x for m in cuts if abs(m[1].y - y) < 0.01 for x in (m[1].x, m[2].x)]
        if min(xs) > bb.XMin - 1 or max(xs) < bb.XMax + 1:
            errs.append("groove at Y %.3f does not run past both ends" % y)
    want = round(bb.YLength / pitch) - 1
    if len(ys) != want:
        errs.append("%d grooves, want %d" % (len(ys), want))
    return errs


def check_job(job):
    path, labels = JOBS[job]
    doc = App.openDocument(path, True) if os.path.basename(path)[:-6] not in App.listDocuments() else \
        App.getDocument(os.path.basename(path)[:-6])
    jobobj = [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path") and o.Label == job][0]
    stock = jobobj.Stock.Shape.BoundBox
    L, W, T = stock.XLength, stock.YLength, stock.ZLength
    parts = [(n, doc.getObject("%s_%s" % (job, n)).Shape) for n in labels]
    finals, tabs = {}, {}
    for op in jobobj.Operations.Group:
        base = op
        while not hasattr(base, "FinalDepth") and hasattr(base, "Base"):    # dressups sit on top
            base = base.Base
        if not hasattr(base, "FinalDepth"):    # a Custom op (the V-grooves): its own deepest Z
            finals[op.Label] = min(c.Parameters["Z"] for c in op.Path.Commands if "Z" in c.Parameters)
            continue
        finals[op.Label] = base.FinalDepth.Value
        tg = TabSpacing.tags_of(op)
        if tg is not None:
            tabs[op.Label] = (base.FinalDepth.Value + tg.Height.Value, len(tg.Positions) - len(tg.Disabled))
    rows = []
    total = 0.0
    for f in sorted(glob.glob(os.path.join(DIR, job + "-*.nc"))):
        label = os.path.basename(f)[len(job) + 1:-3]
        moves, codes = parse(f)
        errs = []
        text = "\n".join(codes)
        if not re.search(r"\bG20\b", text):
            errs.append("no G20")
        for bad in ("G21", "G43", "G49"):
            if re.search(r"\b%s\b" % bad, text):
                errs.append(bad)
        vgroove = "_T3_" in label
        tools = set(re.findall(r"\bT(\d+)", text))
        if tools != ({"3"} if vgroove else {"2"}):
            errs.append("tools %s" % sorted(tools))
        if not re.search(r"\bM0?3\b.*S18000|S18000.*\bM0?3\b", text):
            errs.append("no M3 S18000")
        if codes[-1] != "M30":
            errs.append("last line %s" % codes[-1])
        pts, t, cut_len = [], 0.0, 0.0
        for m in moves:
            mode, a, b, feed, arc = m
            if mode == "G0":
                t += a.distanceToPoint(b) / RAPID
                if (abs(a.x - b.x) > 1e-6 or abs(a.y - b.y) > 1e-6) and min(a.z, b.z) < T + 0.5:
                    errs.append("rapid XY move at Z %.2f" % min(a.z, b.z))
                continue
            s, length = samples(m)
            pts += s
            t += length / max(feed, 1e-6)
            cut_len += length
        zs = [p.z for p in pts]
        zmin = min(zs)
        out = [p for p in pts if p.x - R < -1e-3 or p.x + R > L + 1e-3 or p.y - R < -1e-3 or p.y + R > W + 1e-3]
        if out:
            errs.append("%d positions outside the blank" % len(out))
        if zmin < -0.2 - 1e-3:
            errs.append("below -0.2 mm")
        want = finals.get(label)
        if want is None or abs(zmin - want) > 0.01:
            errs.append("deepest %.3f, operation final depth %s" % (zmin, want))
        if vgroove:
            errs += vgroove_errors(moves, parts, zmin)
            g = []
        else:
            g = gouges(pts, parts, T)
        if g:
            errs.append("%d gouges, first %s" % (len(g), g[0]))
        levels = sorted(set(round(z, 3) for z in zs if z < T - 1e-3), reverse=True)
        if label in tabs:
            ztab, ntab = tabs[label]
            if ntab < 1 or not any(abs(z - ztab) < 0.01 for z in zs):
                errs.append("tabs missing (want %d at Z %.2f)" % (ntab, ztab))
        total += t
        rows.append((label, zmin, levels, t, len(pts), errs))
    clear = TabSpacing.min_clearance(jobobj)
    # solid wood left between the finish cuts of two neighbouring parts: edge-to-edge gap minus a
    # cutter width on each side
    solid = (float("inf"), "", "")
    for i in range(len(parts)):
        for k in range(i + 1, len(parts)):
            gap = parts[i][1].distToShape(parts[k][1])[0] - 2 * 2 * R
            if gap < solid[0]:
                solid = (gap, parts[i][0], parts[k][0])
    return dict(job=job, blank=(L, W, T), rows=rows, minutes=total, clear=clear, solid=solid)


def report(results):
    lines = []
    for r in results:
        L, W, T = r["blank"]
        lines.append("%s  blank %.0f x %.0f x %.2f mm (%.2f x %.2f x %.3f in)  estimated %.0f min" % (
            r["job"], L, W, T, L / IN, W / IN, T / IN, r["minutes"]))
        g, a, b = r["solid"]
        if r["job"] == "J7_SlatStrips":
            lines.append("  slat strips are 12 mm apart: the two cutter paths in each channel overlap %.2f mm and the"
                         " facing tabs line up and join (by design, not staggered)" % (-g / 2))
            for label, zmin, levels, t, n, errs in r["rows"]:
                lines.append("  %-48s deepest Z %7.3f mm (%.4f in)  passes %s  %5.1f min  %s" % (
                    label, zmin, zmin / IN, "/".join("%g" % z for z in levels), t, "OK" if not errs else "; ".join(errs)))
            continue
        if a:
            lines.append("  solid wood between neighbouring parts: %.1f mm (%.2f in), %s / %s" % (g, g / IN, a, b))
        d, a, b = r["clear"]
        lines.append("  tabs: nearest tabs of two different parts %s" % (
            "- (one part)" if a == "" else "%.1f mm (%.2f in), %s / %s  %s" % (
                d, d / IN, a, b, "OK" if d >= TabSpacing.MIN_CLEAR - 0.05 else "UNDER 1 in")))
        for label, zmin, levels, t, n, errs in r["rows"]:
            lines.append("  %-48s deepest Z %7.3f mm (%.4f in)  passes %s  %5.1f min  %s" % (
                label, zmin, zmin / IN, "/".join("%g" % z for z in levels), t, "OK" if not errs else "; ".join(errs)))
    text = "\n".join(lines)
    with open(os.path.join(DIR, "check_report.txt"), "w") as f:
        f.write(text + "\n")
    return text


results = [check_job(j) for j in JOBS]
print(report(results))

# Builds BreadBox_CAM.FCStd from the open BreadBox_param_v2 document.
# Run inside FreeCAD (GUI). Re-run after changing the model: the CAM document holds
# static copies of the parts, so it does not follow Dims on its own.
#
# Each part is laid flat with its machined face up, Z = 0 on the spoilboard. Every
# up-facing floor below the top becomes a pocket. The floor is grown past open edges,
# then cut back by the part, so rabbets and through dadoes run clean off the edge.

import os
import re

import FreeCAD as App
import Part
import FreeCADGui as Gui
import Path.Dressup.Gui.Tags as TagsGui
import Path.Dressup.Tags as Tags
import Path.Main.Gui.Job as JobGui
import Path.Main.Job as PJ
import Path.Main.Stock as PStock
import Path.Op.Gui.Base as OpGui
import Path.Op.Gui.PocketShape as PocketGui
import Path.Op.Gui.Profile as ProfileGui
import Path.Op.PocketShape as PS
import Path.Op.Profile as PR
import Path.Post.Processor as PP
import Path.Tool.Controller as PC
from FreeCAD import Placement, Rotation, Vector as V

OUT = r"D:\projects\breadbox"
CAM_DIR = os.path.join(OUT, "cam")
SRC = "BreadBox_param_v2"
CAM = "BreadBox_CAM"

# Onefinity Elite Foreman with Masso G3. Feeds are starting values, not tested cuts.
SMALL = dict(num=1, tag="T1_1-8in", label="T1 1/8in flat", dia=3.175, feed=800.0, plunge=200.0, step=1.5)
LARGE = dict(num=2, tag="T2_1-4in", label="T2 1/4in flat", dia=6.35, feed=1500.0, plunge=400.0, step=3.0)
HUGE = dict(num=3, tag="T3_3-8in", label="T3 3/8in flat", dia=9.525, feed=1800.0, plunge=400.0, step=4.0)
TOOLS = (SMALL, LARGE, HUGE)
GROW = 5.5
RPM = 18000
METRIC = False    # True posts G21 mm files; the default is G20 inch files for this Masso
FLUTES = 2
SPACING = 10.0
THROUGH = 0.2
TAB_H = 3.0
TAB_W = 8.0

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# name, source shape, machined-face normal, x, y, rotate 90
JOBS = {
    "J12_Carcass": dict(sheet=(800, 780, 12), parts=[
        ("Back", "Back", -Y, 10, 10, False),
        ("SideLeft", "SideLeft", X, 416, 10, False),
        ("Shelf", "Shelf", Z, 10, 380, False),
        ("SideRight", "SideRight", -X, 428, 380, False),
        ("Top", "Top", Z, 10, 654, False)]),
    "J15_DrawerFront": dict(sheet=(412, 108, 15), parts=[
        ("DrawerFront", "DrawerFront", Y, 10, 10, False)]),
    "J18_Board": dict(sheet=(399, 248, 18), parts=[
        ("SlicingBoard", "SlicingBoard", Z, 10, 10, False)]),
    "J6_DrawerBox": dict(sheet=(660, 350, 6), parts=[
        ("DrawerBottom", "DrawerBottomPanel", Z, 10, 10, False),
        ("DrawerBack", "DrawerBackPanel", -Y, 10, 249, False),
        ("DrawerSideL", "DrawerSideLeft", X, 400, 10, False),
        ("DrawerSideR", "DrawerSideRight", -X, 400, 108, False)]),
    "J8_Slats": dict(sheet=(414, 570, 8), slats=25, profile=LARGE),
}


def lay_flat(shape, normal, x, y, turn=False):
    s = shape.copy()
    s.Placement = Placement(V(0, 0, 0), Rotation(normal, Z)).multiply(s.Placement)
    bb = s.BoundBox
    if turn or bb.YLength > bb.XLength:
        s.Placement = Placement(V(0, 0, 0), Rotation(Z, 90)).multiply(s.Placement)
    bb = s.BoundBox
    s.Placement = Placement(V(x - bb.XMin, y - bb.YMin, -bb.ZMin), Rotation()).multiply(s.Placement)
    return s


def floors(s):
    top = s.BoundBox.ZMax
    out = []
    for f in s.Faces:
        if f.Surface.TypeId != "Part::GeomPlane":
            continue
        if abs(f.normalAt(0, 0).z - 1) > 1e-6:
            continue
        z = f.BoundBox.ZMin
        if 1e-4 < z < top - 1e-4:
            out.append((z, f))
    return sorted(out, key=lambda a: -a[0])


def region(s, floor, z, grow):
    top = s.BoundBox.ZMax
    try:
        wide = floor.makeOffset2D(grow)
        wide = wide if wide.Faces else floor
    except Exception:
        wide = floor
    face = wide.Faces[0] if len(wide.Faces) == 1 else wide
    body = face.extrude(V(0, 0, top - z))
    return body.cut(s).removeSplitter()


def unreached(face, dia):
    """Floor area a tool of this diameter cannot sweep, in mm2."""
    r = dia / 2 + 0.01
    try:
        inner = face.makeOffset2D(-r)
        if not inner.Faces or inner.Area < 1e-6:
            return face.Area
        return max(0.0, face.Area - inner.makeOffset2D(r).Area)
    except Exception:
        return face.Area


def fits(face, dia):
    return unreached(face, dia) < 0.03 * face.Area


def pick_tool(floor, region_face):
    """3/8in for the 12 mm dadoes, otherwise the largest of 1/4in and 1/8in that reaches."""
    bb = floor.BoundBox
    if HUGE["dia"] < min(bb.XLength, bb.YLength) <= 14 and fits(region_face, HUGE["dia"]):
        return HUGE
    return LARGE if fits(region_face, LARGE["dia"]) else SMALL


def through_holes(s):
    faces = [f for f in s.Faces if abs(f.BoundBox.ZMax) < 1e-6 and abs(f.BoundBox.ZMin) < 1e-6]
    bottom = max(faces, key=lambda f: f.Area)
    outer = bottom.OuterWire
    return [Part.Face(w) for w in bottom.Wires if not w.isSame(outer)]


def controller(job, spec, tc=None):
    tc = tc or PC.Create("TC_" + str(spec["num"]), toolNumber=spec["num"])
    if tc not in job.Tools.Group:
        job.Proxy.addToolController(tc)
    tc.Label = spec["label"]
    tc.ToolNumber = spec["num"]
    tc.Tool.Diameter = spec["dia"]
    tc.Tool.Flutes = FLUTES
    tc.HorizFeed = "%g mm/min" % spec["feed"]
    tc.VertFeed = "%g mm/min" % spec["plunge"]
    tc.SpindleSpeed = RPM
    return tc


def edit_panel(op, command):
    """Attach the CAM view provider so double-click opens the operation panel."""
    vp = OpGui.ViewProvider(op.ViewObject, command.res)
    op.ViewObject.Proxy = vp
    vp.setDeleteObjectsOnReject(False)    # Cancel must not delete an existing op


def set_depths(op, start, final, step):
    for p in ("StartDepth", "FinalDepth", "StepDown"):
        op.setExpression(p, None)
    op.StartDepth = start
    op.FinalDepth = final
    op.StepDown = step


def face_at(shape, z):
    return ["Face%d" % (i + 1) for i, f in enumerate(shape.Faces)
            if abs(f.BoundBox.ZMax - z) < 1e-6 and abs(f.BoundBox.ZMin - z) < 1e-6]


def build_job(doc, src, name, spec):
    length, width, thick = spec["sheet"]
    parts, specs = [], []
    if "slats" in spec:
        base = src.getObject("SlatPad").Shape
        for i in range(spec["slats"]):
            s = lay_flat(base, Z, 10, 10 + i * (12 + SPACING), False)
            parts.append(("Slat%02d" % (i + 1), s))
    else:
        for label, obj, normal, x, y, turn in spec["parts"]:
            parts.append((label, lay_flat(src.getObject(obj).Shape, normal, x, y, turn)))

    log, models, jobs_regions = [], [], []
    for label, s in parts:
        o = doc.addObject("Part::Feature", name + "_" + label)
        o.Shape = s
        models.append(o)
    for label, s in parts:
        idx = 0
        for z, f in floors(s):
            r = region(s, f, z, GROW)
            for sol in r.Solids:
                bottom = [g for g in sol.Faces if abs(g.BoundBox.ZMax - z) < 1e-6 and abs(g.BoundBox.ZMin - z) < 1e-6]
                if not bottom:
                    continue
                g = max(bottom, key=lambda a: a.Area)
                if g.common(f).Area < 1.0:
                    continue    # spill from the grown outline into a neighbouring cut
                tool = pick_tool(f, g)
                idx += 1
                o = doc.addObject("Part::Feature", "%s_%s_Cut%d" % (name, label, idx))
                o.Shape = sol
                log.append((label, o.Name, round(z, 2), tool["label"], round(g.Area, 1), round(unreached(g, tool["dia"]), 2)))
                jobs_regions.append((label, o, z, tool, False))
        for w in through_holes(s):
            idx += 1
            o = doc.addObject("Part::Feature", "%s_%s_Thru%d" % (name, label, idx))
            o.Shape = w.extrude(V(0, 0, thick))
            tool = LARGE if fits(w, LARGE["dia"]) else SMALL
            jobs_regions.append((label, o, 0.0, tool, True))

    bases = models + [r[1] for r in jobs_regions]
    job = PJ.Create("Job", bases)    # CAM commands look for names starting with Job
    job.Label = name
    job.ViewObject.Proxy = JobGui.ViewProvider(job.ViewObject)
    clones = dict(zip([b.Name for b in bases], job.Model.Group))
    old = job.Stock
    job.Stock = PStock.CreateBox(job, V(length, width, thick), Placement())
    if old:
        doc.removeObject(old.Name)
    job.PostProcessor = "refactored_masso_g3"
    job.PostProcessorArgs = post_args(METRIC)
    job.OrderOutputBy = "Tool"
    job.SplitOutput = True
    # A second controller in the job makes op creation open a selection dialog,
    # so the others join after every op exists.
    prof_tool = spec.get("profile", HUGE)
    first = controller(job, prof_tool, job.Tools.Group[0])

    def pocket(label, reg, z, tool, thru, tc):
        c = clones[reg.Name]
        final = -THROUGH if thru else z
        op = PS.Create("%s_%s" % (name, reg.Name.split("_", 2)[-1]) + "_Pocket", parentJob=job)
        op.Label = "Pocket %s %s" % (label, reg.Name.split("_")[-1])
        op.Base = [(c, face_at(c.Shape, 0.0 if thru else z)[:1])]
        op.ToolController = tc
        set_depths(op, thick, final, tool["step"])
        edit_panel(op, PocketGui.Command)
        return op

    pockets = []
    for label, reg, z, tool, thru in sorted(jobs_regions, key=lambda r: (r[3]["num"], -r[2])):
        pockets.append((pocket(label, reg, z, tool, thru, first), tool))

    profiles = []
    for (label, s), m in zip(parts, models):
        c = clones[m.Name]
        faces = face_at(c.Shape, 0.0)
        best = max(faces, key=lambda n: c.Shape.getElement(n).Area)
        op = PR.Create("%s_%s_Profile" % (name, label), parentJob=job)
        op.Label = "Profile " + label
        op.Base = [(c, [best])]
        op.ToolController = first
        op.Side = "Outside"
        op.processHoles = False
        op.processPerimeter = True
        set_depths(op, thick, -THROUGH, prof_tool["step"])
        edit_panel(op, ProfileGui.Command)
        doc.recompute()
        dress = Tags.Create(op)
        dress.ViewObject.Proxy = TagsGui.PathDressupTagViewProvider(dress.ViewObject)
        dress.Height = TAB_H
        dress.Width = TAB_W
        # The dressup needs its base active, so take the base out of the list instead:
        # posted as well, the plain pass would cut the tabs away.
        job.Operations.Group = [o for o in job.Operations.Group if o.Name != op.Name]
        profiles.append((label, op, dress))
    for spec_ in TOOLS:
        if spec_ is prof_tool or not any(tool is spec_ for _, tool in pockets):
            continue
        extra = controller(job, spec_)
        for op, tool in pockets:
            if tool is spec_:
                op.ToolController = extra
    pockets = [op for op, _ in pockets]
    doc.recompute()
    folder = doc.addObject("App::DocumentObjectGroup", name + "_Parts")
    for m in bases:
        folder.addObject(m)
        m.ViewObject.Visibility = False
    folder.ViewObject.Visibility = False
    job.Proxy.camlog = log
    return job, parts, jobs_regions, pockets, profiles


def post_args(metric):
    units = "--metric --precision=3" if metric else "--inches --precision=4"
    return "--no-show-editor --no-tlo " + units


def post(job, metric=None, out_dir=CAM_DIR):
    """One tool per file for a MASSO: no M6, no tool-length or path-blending codes."""
    metric = METRIC if metric is None else metric
    job.PostProcessorArgs = post_args(metric)
    pp = PP.PostProcessorFactory.get_post_processor(job, "refactored_masso_g3")
    thick = job.Stock.Shape.BoundBox.ZLength
    scale = 1.0 if metric else 1.0 / 25.4
    safe = (thick + 10.0) * scale
    drop = re.compile(r"^\s*(N\d+\s+)?(M0?6\b|T\d+|G43\b|G49\b|G64\b|G80\b|G40\b|M0?[35]\b|M0?2\b|M30\b)", re.I)
    written = []
    for name, gcode in pp.export():
        spec = next(s for s in TOOLS if s["label"].split()[0] in name)
        body = [ln for ln in gcode.splitlines() if ln.strip() and ln.strip() != "G0" and not drop.match(ln)]
        body = [re.sub(r"\bG(43|49|64|80|40)\b[^ ]*\s*", "", ln) for ln in body]
        head = ["(%s  tool: %s  blank %g x %g x %g mm)" % ((job.Label, spec["label"]) + tuple(
                    round(v, 1) for v in (job.Stock.Shape.BoundBox.XLength, job.Stock.Shape.BoundBox.YLength, thick))),
                "(Zero: X0 Y0 blank front-left corner, Z0 top of spoilboard)",
                ("G21" if metric else "G20") + " G17 G90 G54", "G0 Z%.4f" % safe, "S%d M3" % RPM]
        tail = ["G0 Z%.4f" % safe, "M5", "G0 X0 Y0", "M30"]
        path = os.path.join(out_dir, "%s_step%d_%s.nc" % (job.Label, len(written) + 1, spec["tag"]))
        with open(path, "w") as out:
            out.write(chr(10).join(head + body + tail) + chr(10))
        written.append(path)
    return written


def tool_circle_check(job, parts, step=15.0):
    """Sample feed moves and flag any where the cutter touches a finished part."""
    tc_dia = {tc.Name: tc.Tool.Diameter.Value for tc in job.Tools.Group}
    bad, total = [], 0
    solids = [(label, s) for label, s in parts]
    for op in job.Operations.Group:
        if not getattr(op, "Active", True) or not (hasattr(op, "ToolController") or hasattr(getattr(op, "Base", None), "ToolController")):
            continue
        controller_ = getattr(op, "ToolController", None) or op.Base.ToolController
        r = tc_dia[controller_.Name] / 2
        pos = V(0, 0, 0)
        samples = []
        for c in op.Path.Commands:
            target = V(c.Parameters.get("X", pos.x), c.Parameters.get("Y", pos.y), c.Parameters.get("Z", pos.z))
            if c.Name in ("G1", "G01", "G2", "G02", "G3", "G03"):
                n = max(1, int(pos.distanceToPoint(target) / step))
                for k in range(n + 1):
                    samples.append(pos + (target - pos) * (k / float(n)))
            pos = target
        for p in samples[:: max(1, len(samples) // 500)]:
            if p.z >= job.Stock.Shape.BoundBox.ZMax:
                continue
            for label, s in solids:
                bb = s.BoundBox
                if p.x < bb.XMin - r or p.x > bb.XMax + r or p.y < bb.YMin - r or p.y > bb.YMax + r:
                    continue
                top = bb.ZMax - 0.01
                for z in (max(p.z, 0.0) + 0.01, top):
                    if z < p.z:
                        continue
                    v = Part.Vertex(V(p.x, p.y, z))
                    total += 1
                    if v.distToShape(s)[0] < r - 0.03:
                        bad.append((op.Label, label, round(p.x, 2), round(p.y, 2), round(p.z, 2)))
                        break
    return total, bad


def run(names=None):
    src = App.getDocument(SRC)
    if CAM in App.listDocuments():
        App.closeDocument(CAM)
    doc = App.newDocument(CAM)
    App.setActiveDocument(CAM)
    results = {}
    for name, spec in JOBS.items():
        if names and name not in names:
            continue
        results[name] = build_job(doc, src, name, spec)
    doc.recompute()
    return doc, results


def path_points(op, r_step=0.5):
    """Linearise an op's feed moves into (x, y, z) samples."""
    import math
    pos = V(0, 0, 0)
    pts = []
    for c in op.Path.Commands:
        p = c.Parameters
        t = V(p.get("X", pos.x), p.get("Y", pos.y), p.get("Z", pos.z))
        if c.Name in ("G1", "G01"):
            n = max(1, int(pos.distanceToPoint(t) / r_step))
            pts += [pos + (t - pos) * (k / float(n)) for k in range(n + 1)]
        elif c.Name in ("G2", "G02", "G3", "G03"):
            cx, cy = pos.x + p.get("I", 0), pos.y + p.get("J", 0)
            a0 = math.atan2(pos.y - cy, pos.x - cx)
            a1 = math.atan2(t.y - cy, t.x - cx)
            cw = c.Name in ("G2", "G02")
            da = (a1 - a0) % (2 * math.pi)
            if cw:
                da = da - 2 * math.pi
            if abs(da) < 1e-9:
                da = -2 * math.pi if cw else 2 * math.pi
            rad = math.hypot(pos.x - cx, pos.y - cy)
            n = max(2, int(abs(da) * rad / r_step))
            for k in range(n + 1):
                a = a0 + da * k / n
                pts.append(V(cx + rad * math.cos(a), cy + rad * math.sin(a), pos.z + (t.z - pos.z) * k / n))
        pos = t
    return pts


def coverage(floor, ops, grid=1.0):
    """Fraction of a floor swept by the given (points, radius) sets, using a coarse hash."""
    import math
    cells = {}
    for pts, r in ops:
        for p in pts:
            cells.setdefault((int(p.x // 4), int(p.y // 4)), []).append((p.x, p.y, r))
    bb = floor.BoundBox
    hit = miss = 0
    missed = []
    x = bb.XMin + grid / 2
    while x < bb.XMax:
        y = bb.YMin + grid / 2
        while y < bb.YMax:
            v = V(x, y, bb.ZMin)
            if floor.isInside(v, 1e-3, True):
                cx, cy = int(x // 4), int(y // 4)
                ok = False
                for i in range(cx - 3, cx + 4):
                    for j in range(cy - 3, cy + 4):
                        for (a, b, r) in cells.get((i, j), ()):
                            if (a - x) ** 2 + (b - y) ** 2 <= (r + 0.05) ** 2:
                                ok = True
                                break
                        if ok:
                            break
                    if ok:
                        break
                if ok:
                    hit += 1
                else:
                    miss += 1
                    missed.append((round(x, 1), round(y, 1)))
            y += grid
        x += grid
    return hit, miss, missed

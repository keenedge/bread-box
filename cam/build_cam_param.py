# Adds a live CAM Job for the 12 mm carcass parts inside BreadBox_param_v2.
# Run inside FreeCAD (GUI) with BreadBox_param_v2 open.
#
# Each carcass body gets a Draft clone whose Placement is an expression:
#   nest translation (from Dims) * lay-flat rotation * the body's own Placement
# so the laid-flat parts follow Dims. The Job models those clones, and the
# operations use faces of the parts, so depths follow the model on recompute.

import os
import sys

import Draft
import FreeCAD as App
import FreeCADGui as Gui
import Path.Dressup.Gui.Tags as TagsGui
import Path.Dressup.Tags as Tags
import Path.Main.Gui.Job as JobGui
import Path.Main.Job as PJ
import Path.Main.Stock as PStock
import Path.Op.Gui.PocketShape as PocketGui
import Path.Op.Gui.Profile as ProfileGui
import Path.Op.PocketShape as PS
import Path.Op.Profile as PR
from FreeCAD import Placement, Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_cam as B  # noqa: E402  tools, feeds, post, checks

DOC = "BreadBox_param_v2"
JOB_LABEL = "J12_Carcass"
FOLDER = "CAM_J12_Carcass_Parts"
SHEET = (800.0, 780.0, 12.0)
OUT_DIR = os.path.join(B.CAM_DIR, "param_v2")

# body, lay-flat rotation axis and degrees, nest translation from Dims.
# Nest corners match the earlier J12 sheet: Back (10, 10), SideLeft (416, 10),
# Shelf (10, 380), SideRight (428, 380), Top (10, 654).
PARTS = [
    ("Back", "1; 0; 0", -90, "create(<<vector>>; 10 mm - Dims.Wall; 10 mm; Dims.Depth)"),
    ("SideLeft", "0; 1; 0", -90, "create(<<vector>>; 416 mm + Dims.Height; 10 mm; 0 mm)"),
    ("Shelf", "0; 0; 1", 0,
     "create(<<vector>>; 10 mm - Dims.Wall + Dims.ShelfDadoDepth; 380 mm; -Dims.BayHeight)"),
    ("SideRight", "0; 1; 0", 90, "create(<<vector>>; 428 mm; 380 mm; Dims.Width)"),
    ("Top", "0; 0; 1", 0,
     "create(<<vector>>; 10 mm - Dims.Wall + Dims.TopDadoDepth; 654 mm - Dims.TopRadius; -Dims.TopZ)"),
]


def flat_expression(body, axis, angle, move):
    rot = "create(<<rotation>>; create(<<vector>>; %s); %g)" % (axis, angle)
    return "create(<<placement>>; %s; %s) * %s.Placement" % (move, rot, body)


def make_flats(doc):
    folder = doc.getObject(FOLDER) or doc.addObject("App::DocumentObjectGroup", FOLDER)
    flats = []
    for body, axis, angle, move in PARTS:
        c = Draft.make_clone(doc.getObject(body))
        c.Label = "Flat_" + body
        c.setExpression("Placement", flat_expression(body, axis, angle, move))
        folder.addObject(c)
        flats.append(c)
    doc.recompute()
    for c in flats:
        c.ViewObject.Visibility = False
    folder.ViewObject.Visibility = False
    return flats


def pick_tool(face):
    bb = face.BoundBox
    narrow = min(bb.XLength, bb.YLength)
    if narrow <= 6.5:
        return B.SMALL
    if B.HUGE["dia"] < narrow <= 14:
        return B.HUGE
    return B.LARGE


def open_edges(shape, face):
    """Straight floor edges lying on the part outline: the dado runs off the part there."""
    bb = shape.BoundBox
    out = []
    for i, e in enumerate(shape.Edges):
        if not any(e.isSame(fe) for fe in face.Edges) or e.Curve.TypeId != "Part::GeomLine":
            continue
        a, b = e.Vertexes[0].Point, e.Vertexes[-1].Point
        for lo, hi, k in ((bb.XMin, bb.XMax, "x"), (bb.YMin, bb.YMax, "y")):
            pa, pb = getattr(a, k), getattr(b, k)
            if (abs(pa - lo) < 1e-6 and abs(pb - lo) < 1e-6) or (abs(pa - hi) < 1e-6 and abs(pb - hi) < 1e-6):
                out.append("Edge%d" % (i + 1))
    return out


def link_model(flats, clones):
    """The Job copies its models with a fixed Placement; drive it from the live flats."""
    for flat, clone in zip(flats, clones):
        clone.setExpression("Placement", flat.Name + ".Placement")


def refresh_tabs(doc=None, count=4):
    """Tabs are stored as fixed X/Y points and switch off when the outline moves.
    Run after any Dims change that moves or resizes a part, then post again."""
    doc = doc or App.getDocument(DOC)
    job = [o for o in doc.Objects if o.Name.startswith("Job") and o.Label == JOB_LABEL][0]
    tags = [o for o in job.Operations.Group if hasattr(o, "Positions")]
    for t in tags:
        t.Proxy.setup(t)
        t.Proxy.generateTags(t, count)
    doc.recompute()
    return [(t.Label, len(t.Positions), list(t.Disabled)) for t in tags]


def build(doc=None):
    doc = doc or App.getDocument(DOC)
    App.setActiveDocument(doc.Name)
    Gui.ActiveDocument = Gui.getDocument(doc.Name)
    flats = make_flats(doc)

    job = PJ.Create("Job", flats)    # CAM commands look for names starting with Job
    job.Label = JOB_LABEL
    job.ViewObject.Proxy = JobGui.ViewProvider(job.ViewObject)
    old = job.Stock
    job.Stock = PStock.CreateBox(job, V(*SHEET), Placement())
    if old:
        doc.removeObject(old.Name)
    job.PostProcessor = "refactored_masso_g3"
    job.PostProcessorArgs = B.post_args(False)
    job.OrderOutputBy = "Tool"
    job.SplitOutput = True
    clones = list(job.Model.Group)
    link_model(flats, clones)

    # Ops are created with only the profile tool present: a second controller opens a dialog.
    first = B.controller(job, B.HUGE, job.Tools.Group[0])
    pockets = []
    for (body, *_), clone in zip(PARTS, clones):
        s = clone.Shape
        floors = []
        for i, f in enumerate(s.Faces):
            if f.Surface.TypeId != "Part::GeomPlane" or abs(f.normalAt(0, 0).z - 1) > 1e-6:
                continue
            z = f.BoundBox.ZMin
            if 1e-4 < z < s.BoundBox.ZMax - 1e-4:
                floors.append((i, f, z))
        for i, f, z in sorted(floors, key=lambda a: -a[2]):
            tool = pick_tool(f)
            op = PS.Create("Pocket", parentJob=job)
            op.Label = "Pocket %s %s" % (body, {1: "1-8", 2: "1-4", 3: "3-8"}[tool["num"]])
            op.Base = [(clone, ["Face%d" % (i + 1)])]
            op.ToolController = first
            op.setExpression("StepDown", None)
            op.StepDown = tool["step"]
            edges = open_edges(s, f)
            if edges:
                op.ExtensionFeature = [(clone, ["Face%d:%s" % (i + 1, e) for e in edges])]
                op.setExpression("ExtensionLengthDefault", None)
                op.ExtensionLengthDefault = B.GROW
            B.edit_panel(op, PocketGui.Command)
            pockets.append((op, tool, body, edges))

    profiles = []
    for (body, *_), clone in zip(PARTS, clones):
        s = clone.Shape
        bottom = max((i for i, f in enumerate(s.Faces) if abs(f.BoundBox.ZMax) < 1e-6 and abs(f.BoundBox.ZMin) < 1e-6),
                     key=lambda i: s.Faces[i].Area)
        op = PR.Create("Profile", parentJob=job)
        op.Label = "Profile " + body
        op.Base = [(clone, ["Face%d" % (bottom + 1)])]
        op.ToolController = first
        op.Side = "Outside"
        op.processHoles = False
        op.processPerimeter = True
        for p in ("FinalDepth", "StepDown"):
            op.setExpression(p, None)
        op.FinalDepth = -B.THROUGH
        op.StepDown = B.HUGE["step"]
        B.edit_panel(op, ProfileGui.Command)
        doc.recompute()
        dress = Tags.Create(op)
        dress.ViewObject.Proxy = TagsGui.PathDressupTagViewProvider(dress.ViewObject)
        dress.Label = "Tabs " + body
        dress.Height = B.TAB_H
        dress.Width = B.TAB_W
        # The dressup needs its base active, so take the base out of the list instead:
        # posted as well, the plain pass would cut the tabs away.
        job.Operations.Group = [o for o in job.Operations.Group if o.Name != op.Name]
        profiles.append((op, dress))

    for spec in (B.SMALL, B.LARGE):
        if any(tool is spec for _, tool, _, _ in pockets):
            extra = B.controller(job, spec)
            for op, tool, _, _ in pockets:
                if tool is spec:
                    op.ToolController = extra
    # Pockets ordered by tool, then the tabbed profiles
    rank = {o.Name: n for n, (o, t, _, _) in enumerate(sorted(pockets, key=lambda p: p[1]["num"]))}
    ops = list(job.Operations.Group)
    job.Operations.Group = sorted([o for o in ops if o.Name in rank], key=lambda o: rank[o.Name]) + \
        [o for o in ops if o.Name not in rank]
    doc.recompute()
    return job, flats, clones, pockets, profiles

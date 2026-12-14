# CAM for the 12 mm ash bread box, cut with one tool only: T2, a 1/4in 2-flute flat endmill.
# Run inside FreeCAD (GUI) with BreadBox_param_v2 open. Rebuild after changing Dims:
#
#   import sys; sys.path.insert(0, r"D:\projects\breadbox\cam")
#   import build_cam_12mm as C
#   C.build_all()          # or step by step: C.build("J12_BoxSides") ... C.save(...)
#   then run cam\post_per_op.py to write the per-operation .nc files.
#
# Jobs
#   All three jobs are in one CAM file, cam\param_v2\BreadBox_CAM_12mm.FCStd; the model has no CAM.
#   J12_BoxSides     SideLeft, SideRight (end to end)                        12 mm blank
#   J12_BoxBackTop   Back, Top (side by side)                                12 mm blank
#   J12_Shelf        Shelf                                                   12 mm blank
#   J12_Drawer       DrawerFront, DrawerBack, DrawerSideL/R                      12 mm blank
#   J12_SlicingBoard SlicingBoard (grain along the slots)                        12 mm blank
#   J6_DrawerBottom  DrawerBottom                                                6.35 mm blank
#   J7_SlatStrips    4 loose slat strips per run (run it 6 times)                7 mm blank
#   J7_SlatMat       canvas-backed slat mat: T3 V-grooves, T2 trim               7 mm + canvas
#
# Each part is copied from the model, laid flat with its machined face up and nested on the
# blank with the grain along X (the blank's long side). Z0 is the spoilboard top, so the part
# sits on Z = 0 and its top is the blank thickness. Every up-facing floor below the top is a
# pocket: the floor is grown past open edges and cut back by the part (the region the cutter
# may clear). Through holes go to -0.2 mm. Outside profiles go to -0.2 mm with 4 tabs.
# The parts are static copies: rerun this script after changing the model.

import math
import os

import FreeCAD as App
import FreeCADGui as Gui
import Part
import Path.Dressup.Gui.RampEntry as Ramp
import Path.Dressup.Gui.Tags as TagsGui
import Path.Dressup.Tags as Tags
import tab_spacing as TabSpacing
import Path.Main.Gui.Job as JobGui
import Path.Main.Job as PJ
import Path.Main.Stock as PStock
import Path.Op.Gui.Base as OpGui
import Path.Op.Gui.PocketShape as PocketGui
import Path.Op.Gui.Profile as ProfileGui
import Path.Op.PocketShape as PS
import Path.Op.Profile as PR
from FreeCAD import Placement, Rotation, Vector as V

ROOT = os.environ.get("BREADBOX_ROOT", r"D:\projects\breadbox")
CAM_DIR = os.path.join(ROOT, "cam")
OUT_DIR = os.path.join(CAM_DIR, "param_v2", "per_op")
MODEL = "BreadBox_param_v2"
CAM_DOC = "BreadBox_CAM_12mm"
CAM_FILE = os.path.join(CAM_DIR, "param_v2", CAM_DOC + ".FCStd")

# The only tool. Feeds are starting values, not tested cuts.
# 2026-12-03 (Max): 18000 rpm, 0.004 in chip load -> 145 in/min; plunge and ramp 35 in/min.
T2 = dict(num=2, label="T2 1/4in flat", dia=6.35, feed=145 * 25.4, plunge=35 * 25.4, step=3.175, rpm=18000, flutes=2)
STEP_SLOT = 0.100 * 25.4      # full-width slots (pocket no wider than SLOT_MAX)
STEP_POCKET = 0.125 * 25.4    # pocket clearing
STEP_PROFILE = 0.200 * 25.4   # profiles: equal passes of at most this
STEPOVER = 40                 # % of the tool, pocket clearing
SLOT_MAX = 7.2                # narrowest width (mm) at or below which a pocket counts as a slot
FINISH = 0.012 * 25.4         # wall stock left by roughing, taken by one full-depth finish pass
RAMP_ANGLE = 85.0             # ramp dressup angle from vertical: 85 = a 5 deg ramp
RAMP_METHOD = "RampMethod1"
GAP = 12.0          # between parts and to the blank edge (at least 10)
GROW = 5.5          # floors grow this far past open edges
THROUGH = 0.2       # through cuts go this far into the spoilboard
TAB_H, TAB_W, TABS = 6.0, 12.0, 8
TAB_H_J6 = 3.0
SAFE_ABOVE = 5.0    # rapid height above the blank top
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# label, model object, grain axis in the model (None = longest in-plane axis)
# columns are laid out left to right along X; parts in a column stack along Y.
# Parts that face each other across the blank are PART_GAP apart edge to edge: 1 in of solid wood plus
# two tab widths, so the tabs of the two parts never share the strip between them (Max, 2026-12-03).
# The Top above the Shelf is closer (SOLID_GAP: 1 in of solid wood between the two finish cuts) so
# the Back/Shelf/Top panel stays under 14.5 in glued (with 10 mm edge margins on that column).
PART_GAP = 25.4 + 2 * 12.0
SOLID_GAP = 25.4 + 2 * 6.35
EDGE_TIGHT = 10.0

# 2026-12-10 (fit-glued-panels): the 12 mm and 6.35 mm panels are already glued and planed (Max's
# measured sizes, inches, length along the grain x width). The box is sized to fit them with Max's
# spacing: 3/8 in between parts, at least 3/8 in to the long-grain edges and 1 in to the ends. The parts
# are centred on the panel. At 3/8 in the two cutter paths between parts overlap, so tabs go only on
# edges that face the panel edge (tabs_outer_only), never on an edge that faces another part.
TIGHT_GAP = 0.375 * 25.4
MIN_END = 1.0 * 25.4
MIN_SIDE = 0.375 * 25.4
MIN_END_JOB = {"J12_BoxBackTop": 0.25 * 25.4 + 6.35}   # Max: on the back/top panel only, the CUT may come to 1/4 in from the ends (part edge 1/4 in + the bit)
PANELS_IN = {"J12_BoxSides": (31.5, 11.5), "J12_BoxBackTop": (31.5, 14.5), "J12_Shelf": (18.5, 10.5),
             "J12_Drawer": (27.0, 11.5), "J12_SlicingBoard": (12.0, 14.5), "J6_DrawerBottom": (18.0, 11.0)}


def _place_boxsides(sz):
    return {"SideLeft": (GAP, GAP), "SideRight": (GAP + sz["SideLeft"][0] + TIGHT_GAP, GAP)}


def _place_backtop(sz):
    # Back and Top side by side. Since the 2026-12-04 resize (box 207 deep) the Shelf no longer fits
    # above the Top within a 14.5 in glue-up, so it has its own blank (J12_Shelf).
    # Top centred across the panel beside the taller Back (Max, 2026-12-10)
    return {"Back": (GAP, GAP), "Top": (GAP + sz["Back"][0] + TIGHT_GAP, GAP + (sz["Back"][1] - sz["Top"][1]) / 2)}


def _place_drawer(sz):
    x = GAP + max(sz["DrawerFront"][0], sz["DrawerBack"][0]) + TIGHT_GAP
    y = GAP + max(sz["DrawerFront"][1], sz["DrawerSideL"][1]) + TIGHT_GAP
    return {"DrawerFront": (GAP, GAP), "DrawerBack": (GAP, y), "DrawerSideL": (x, GAP), "DrawerSideR": (x, y)}


# Slats: two ways to make the 20 tambour strips (Max, 2026-12-04). Both from a 7 mm planed board.
# J7_SlatStrips: loose 12 mm strips, 4 per blank (fits board D's 4.5 in), 12 mm apart: the two cutter paths
#   in each channel (6.35 each) overlap 0.35 mm, so the channel clears fully, and the facing tabs (same X,
#   not staggered) join into one bridge from strip to strip; the outer strips' tabs hold the set to the
#   frame. Run the job as many times as needed (SlatCount + 2 strips).
# J7_SlatMat: the board with canvas glued to its back, canvas down: a 30 deg V-bit (T3) cuts a V at every
#   slat joint down to 0.2 mm above the canvas, then T2 trims the ends and edges (wood only, no tabs:
#   tape or clamp it outside the trim line; the canvas holds the slats together).
SLAT_STRIPS_PER_BLANK = 4
SLAT_STRIP_GAP = 12.0
T3 = dict(num=3, label="T3 30deg V-bit", angle=30.0, dia=6.35, feed=60 * 25.4, plunge=20 * 25.4, rpm=18000)
V_ABOVE_CANVAS = 0.2
V_STEP = 1.7


def _dims(model):
    return model.getObject("Dims")


def _strip(model):
    d = _dims(model)
    return Part.makeBox(d.SlatLen.Value, d.SlatWidth.Value, d.SlatThick.Value)


def _place_strips(sz):
    return {"Strip%02d" % (k + 1): (GAP, EDGE_TIGHT + k * (12.0 + SLAT_STRIP_GAP)) for k in range(len(sz))}


JOBS = {
    # Every glued blank is at most about 14.5 in wide (with trim) to plane in one pass on a 15 in planer.
    "J12_BoxSides": dict(doc=CAM_DOC, thick=12.0, columns=[
        [("SideLeft", "SideLeft", Z)],
        [("SideRight", "SideRight", Z)]], place=_place_boxsides),
    # 2026-12-10 (lid-under-top, 455.6 wide): the Back's grain runs left to right so its blank stays
    # under 14.5 in (it is 432 wide, 320 high).
    "J12_BoxBackTop": dict(doc=CAM_DOC, thick=12.0, columns=[
        [("Back", "Back", X)],
        [("Top", "Top", X)]], place=_place_backtop),
    "J12_Shelf": dict(doc=CAM_DOC, thick=12.0, columns=[
        [("Shelf", "Shelf", X)]]),
    "J12_Drawer": dict(doc=CAM_DOC, thick=12.0, columns=[
        [("DrawerFront", "DrawerFront", None), ("DrawerBack", "DrawerBackPanel", None)],
        [("DrawerSideL", "DrawerSideLeft", None), ("DrawerSideR", "DrawerSideRight", None)]], place=_place_drawer),
    # grain front to back, along the slots (the board's short side), as on the `small` box
    "J12_SlicingBoard": dict(doc=CAM_DOC, thick=12.0, columns=[
        [("SlicingBoard", "SlicingBoard", Y)]]),
    "J6_DrawerBottom": dict(doc=CAM_DOC, thick=6.35, columns=[
        [("DrawerBottom", "DrawerBottomPanel", None)]]),
    "J7_SlatStrips": dict(doc=CAM_DOC, thick=7.0, columns=[
        [("Strip%02d" % (k + 1), _strip, X) for k in range(SLAT_STRIPS_PER_BLANK)]],
        place=_place_strips, edge_y=EDGE_TIGHT, tabs=4, tab_h=3.0, stagger=False),
    "J7_SlatMat": dict(doc=CAM_DOC, thick=None, builder="build_mat"),
}

# model feature name (after the body name) -> name used in operation labels
FEATURE_NAMES = {"Dado": "ShelfDado", "TopDado": "TopRabbet", "LipEase": "LipEase", "Groove": "TambourGroove",
                 "SideDado": "SideDados", "BottomDado": "BottomGroove", "Rabbet": "BoardRabbet",
                 "BackDado": "BackDado", "Slot": "Slots", "SlotPattern": "Slots",
                 "BackRabbet": "BackRabbet", "EndRabbet": "EndRabbet"}


# ---------------------------------------------------------------- geometry

def _flat(f):
    return f.Surface.TypeId == "Part::GeomPlane" and f.BoundBox.ZLength < 1e-6


def _point_on(f):
    pts, tris = f.tessellate(0.5)
    a, b, c = (pts[i] for i in tris[0])
    return (a + b + c) * (1.0 / 3.0)


def _facing(s, f):
    """+1 if material is below the flat face (a floor), -1 if above (a ceiling), 0 if both."""
    p = _point_on(f)
    below = s.isInside(p - V(0, 0, 0.02), 1e-4, False)
    above = s.isInside(p + V(0, 0, 0.02), 1e-4, False)
    return 1 if below and not above else (-1 if above and not below else 0)


def _horizontal(f, up):
    return _flat(f)    # orientation is checked against the solid where it matters


def _inside_faces(s, up):
    top = s.BoundBox.ZMax
    bot = s.BoundBox.ZMin
    return [f for f in s.Faces if _flat(f) and bot + 1e-4 < f.BoundBox.ZMin < top - 1e-4
            and _facing(s, f) == (1 if up else -1)]


def _rotate_to_z(normal):
    if (normal - Z).Length < 1e-9:
        return Rotation()
    if (normal + Z).Length < 1e-9:
        return Rotation(X, 180)
    return Rotation(normal, Z)


def machined_face(shape):
    """Pick the face normal to lay up: no faces may point down inside the part (they could
    not be reached from above), then the most floors, then the positive direction."""
    bb = shape.BoundBox
    axis = min(((bb.XLength, X), (bb.YLength, Y), (bb.ZLength, Z)), key=lambda a: a[0])[1]
    best = None
    for n in (axis, axis * -1):
        s = shape.copy()
        s.Placement = Placement(V(), _rotate_to_z(n)).multiply(s.Placement)
        bad, good = len(_inside_faces(s, False)), len(_inside_faces(s, True))
        key = (bad, -good, 0 if n.x + n.y + n.z > 0 else 1)
        if best is None or key < best[0]:
            best = (key, n)
    return best[1]


def lay_flat(shape, grain, x, y):
    """Placement that puts the machined face up, the grain along X and the bounding box
    corner at (x, y, 0). Returns (placement, flat shape, normal)."""
    n = machined_face(shape)
    r1 = _rotate_to_z(n)
    bb = shape.BoundBox
    if grain is None:
        dims = [(bb.XLength, X), (bb.YLength, Y), (bb.ZLength, Z)]
        grain = max((d for d in dims if abs(d[1].dot(n)) < 0.5), key=lambda d: d[0])[1]
    g = r1.multVec(grain)
    r2 = Rotation(Z, -math.degrees(math.atan2(g.y, g.x)))
    rot = r2.multiply(r1)
    s = shape.copy()
    s.Placement = Placement(V(), rot).multiply(s.Placement)
    b = s.BoundBox
    move = Placement(V(x - b.XMin, y - b.YMin, -b.ZMin), Rotation())
    pl = move.multiply(Placement(V(), rot))
    s = shape.copy()
    s.Placement = pl.multiply(s.Placement)
    return pl, s, n


def region(s, floor, z, grow=GROW):
    """What the cutter may clear down to a floor: the floor grown past open edges, up to the
    top, less the part."""
    top = s.BoundBox.ZMax
    try:
        wide = floor.makeOffset2D(grow, 2)
        wide = wide if wide.Faces else floor
    except Exception:
        wide = floor
    face = wide.Faces[0] if len(wide.Faces) == 1 else wide
    return face.extrude(V(0, 0, top - z)).cut(s).removeSplitter()


def floors(s):
    return sorted(((f.BoundBox.ZMin, f) for f in _inside_faces(s, True)), key=lambda a: -a[0])


def outline_face(s):
    """The face at the bottom or top whose outer wire encloses the most: the part's outline."""
    top = s.BoundBox.ZMax
    faces = [f for f in s.Faces if _horizontal(f, True) or _horizontal(f, False)]
    faces = [f for f in faces if abs(f.BoundBox.ZMin) < 1e-6 or abs(f.BoundBox.ZMin - top) < 1e-6]
    return max(faces, key=lambda f: Part.Face(f.OuterWire).Area)


def through_holes(s):
    """Holes in the bottom face: only through cuts reach it."""
    out = []
    for f in s.Faces:
        if _flat(f) and abs(f.BoundBox.ZMin - s.BoundBox.ZMin) < 1e-6:
            out += [Part.Face(w) for w in f.Wires if not w.isSame(f.OuterWire)]
    return out


def face_names_at(shape, z):
    return ["Face%d" % (i + 1) for i, f in enumerate(shape.Faces)
            if _horizontal(f, True) or _horizontal(f, False)
            if abs(f.BoundBox.ZMax - z) < 1e-6 and abs(f.BoundBox.ZMin - z) < 1e-6]


def removed_volumes(model, body_name):
    """Global removed volume of each pocket feature of a body, for naming the cuts."""
    body = model.getObject(body_name)
    out = []
    for f in body.Group:
        if f.TypeId in ("PartDesign::Pocket", "PartDesign::LinearPattern") and f.BaseFeature:
            v = f.BaseFeature.Shape.cut(f.Shape)
            v.Placement = body.Placement.multiply(v.Placement)
            out.append((f.Name[len(body_name):] if f.Name.startswith(body_name) else f.Name, v))
    return out


def feature_name(cut_global, removed, default="LipRabbet"):
    """Model features this cut makes, biggest first; joined cuts get both names."""
    hits = []
    for name, v in removed:
        if not cut_global.BoundBox.intersect(v.BoundBox):
            continue
        c = cut_global.common(v).Volume
        if c > 1.0:
            hits.append((c, FEATURE_NAMES.get(name, name)))
    if not hits:
        return default
    hits.sort(reverse=True)
    names = []
    for c, n in hits:
        if c > 0.1 * hits[0][0] and n not in names:
            names.append(n)
    return "And".join(names)


# ---------------------------------------------------------------- CAM objects

def controller(job):
    """The job's one tool controller, set up in code so no tool dialog can open."""
    tc = job.Tools.Group[0]
    tc.Label = "%s %s" % (T2["label"], job.Label)    # labels are unique in a document
    tc.ToolNumber = T2["num"]
    tc.Tool.Diameter = T2["dia"]
    if hasattr(tc.Tool, "Flutes"):
        tc.Tool.Flutes = T2["flutes"]
    if hasattr(tc.Tool, "CuttingEdgeHeight"):
        tc.Tool.CuttingEdgeHeight = 25.0
    tc.HorizFeed = "%g mm/min" % T2["feed"]
    tc.VertFeed = "%g mm/min" % T2["plunge"]
    tc.HorizRapid = "5000 mm/min"
    tc.VertRapid = "2000 mm/min"
    tc.SpindleSpeed = T2["rpm"]
    tc.SpindleDir = "Forward"
    return tc


def edit_panel(op, command):
    vp = OpGui.ViewProvider(op.ViewObject, command.res)
    op.ViewObject.Proxy = vp
    vp.setDeleteObjectsOnReject(False)


def set_depths(op, start, final, step):
    for p in ("StartDepth", "FinalDepth", "StepDown"):
        op.setExpression(p, None)
    op.StartDepth = start
    op.FinalDepth = final
    op.StepDown = step


def _body_shape(model, body):
    """A model body by name, or a shape made by a function of the model (the loose slat strips)."""
    return body(model) if callable(body) else model.getObject(body).Shape


def nest(columns, model, place=None, edge_y=None):
    """Lay out the parts column by column (or at the lower-left corners place(sizes) gives).
    Returns [(label, body, placement, flat shape)], size."""
    if place is not None:
        parts = [p for col in columns for p in col]
        sizes = {}
        for label, body, grain in parts:
            _, s0, _ = lay_flat(_body_shape(model, body), grain, 0.0, 0.0)
            sizes[label] = (s0.BoundBox.XLength, s0.BoundBox.YLength)
        at = place(sizes)
        out = []
        for label, body, grain in parts:
            pl, s, n = lay_flat(_body_shape(model, body), grain, at[label][0], at[label][1])
            out.append((label, body, pl, s))
        length = max(o[3].BoundBox.XMax for o in out) + GAP
        width = max(o[3].BoundBox.YMax for o in out) + (GAP if edge_y is None else edge_y)
        return out, (round(length, 1), round(width, 1))
    out = []
    x = GAP
    ymax = 0.0
    for col in columns:
        y = GAP
        width = 0.0
        for label, body, grain in col:
            pl, s, n = lay_flat(_body_shape(model, body), grain, x, y)
            out.append((label, body, pl, s))
            y += s.BoundBox.YLength + GAP
            width = max(width, s.BoundBox.XLength)
        ymax = max(ymax, y)
        x += width + GAP
    return out, (round(x, 1), round(ymax, 1))


def centre_on_panel(name, parts):
    """Move the nested parts to the middle of the measured panel; check Max's minimum margins."""
    L, W = [v * 25.4 for v in PANELS_IN[name]]
    bb = parts[0][3].BoundBox
    for p in parts[1:]:
        bb.add(p[3].BoundBox)
    dx = (L - bb.XLength) / 2 - bb.XMin
    dy = (W - bb.YLength) / 2 - bb.YMin
    assert (L - bb.XLength) / 2 >= MIN_END_JOB.get(name, MIN_END) - 1e-6, (name, "ends", (L - bb.XLength) / 2)
    assert (W - bb.YLength) / 2 >= MIN_SIDE - 1e-6, (name, "edges", (W - bb.YLength) / 2)
    out = []
    for label, body, pl, s in parts:
        s2 = s.copy()
        s2.translate(V(dx, dy, 0))
        out.append((label, body, App.Placement(V(dx, dy, 0), App.Rotation()).multiply(pl), s2))
    return out, (round(L, 1), round(W, 1))


def get_doc(name):
    if name in App.listDocuments():
        return App.getDocument(name)
    if name == CAM_DOC:
        if os.path.exists(CAM_FILE):
            return App.openDocument(CAM_FILE)
        doc = App.newDocument(CAM_DOC)
        doc.saveAs(CAM_FILE)
        return doc
    raise RuntimeError("open %s first" % name)


def remove_job(doc, name):
    """Delete a job built by this script, with its parts folder and every CAM object in it."""
    jobs = [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path")
            and (o.Label == name or o.Label.rstrip("0123456789") == name)]
    folder = doc.getObject(name + "_Parts")
    names = []

    def walk(o):
        if o is None or o.Name in names:
            return
        names.append(o.Name)
        for c in list(getattr(o, "Group", []) or []):
            walk(c)
        for attr in ("Stock", "SetupSheet", "Operations", "Tools", "Model"):
            walk(getattr(o, attr, None))
        for attr in ("Base", "Tool"):
            c = getattr(o, attr, None)
            if hasattr(c, "Name") and c.TypeId.startswith(("Path", "Part::FeaturePython")):
                walk(c)
    for j in jobs:
        walk(j)
        for op in list(j.Operations.Group):
            walk(op)
    walk(folder)
    for n in names:    # free the labels first: a deleted job otherwise keeps its label taken
        o = doc.getObject(n)
        if o is not None:
            o.Label = "zzdel_" + n
    for n in reversed(names):
        if doc.getObject(n):
            doc.removeObject(n)
    # tool bit shape bodies left behind by deleted tool controllers
    for b in [o for o in doc.Objects if o.TypeId == "PartDesign::Body" and not o.InList
              and o.Label.startswith("Endmill") and any(g.Name.startswith("PropertyBag") for g in o.Group)]:
        b.removeObjectsFromDocument()
        doc.removeObject(b.Name)
    doc.recompute()
    return len(names)


def equal_step(depth, most):
    n = max(1, int(math.ceil(depth / most - 1e-6)))
    return depth / n


def reach(f, rad):
    """Area a cutter of radius rad can sweep inside face f (the face opened by rad)."""
    try:
        o = f.makeOffset2D(-rad, 0)
        if o.isNull() or o.Area < 1e-6:
            return 0.0
        return o.makeOffset2D(rad, 0).Area
    except Exception:
        return 0.0


def loses(faces, rad):
    """True if a cutter of radius rad misses some part of the faces that the 1/4 in bit reaches:
    a groove, slot or neck narrower than 2 * rad. Corner rounding alone stays under the tolerance."""
    r0 = T2["dia"] / 2 + 0.01
    for f in faces:
        full = reach(f, r0)
        if full - reach(f, rad) > 3.0 + 0.005 * full:
            return True
    return False


def narrowest(faces):
    """Width of the narrowest groove, slot or neck in the faces (to 0.01 mm), at least the bit."""
    lo, hi = T2["dia"] / 2, 50.0
    if not loses(faces, hi):
        return 2 * hi
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if loses(faces, mid) else (mid, hi)
    return 2 * lo


def add_ramp(job, base):
    doc = job.Document
    obj = doc.addObject("Path::FeaturePython", "RampEntryDressup")
    dbo = Ramp.ObjectDressup(obj)
    obj.Base = base
    job.Proxy.addOperation(obj, base)
    obj.ViewObject.Proxy = Ramp.ViewProviderDressup(obj.ViewObject)
    dbo.setup(obj)
    obj.Angle = RAMP_ANGLE
    obj.Method = RAMP_METHOD
    obj.RampFeedRate = "Vertical Feed Rate"
    base.ViewObject.Visibility = False
    return obj


def drop_from_list(job, *objs):
    names = [o.Name for o in objs]
    job.Operations.Group = [o for o in job.Operations.Group if o.Name not in names]
    for o in objs:
        o.ViewObject.Visibility = False


def finish_base(doc, folder, label, base, faces):
    """The finish pass follows the faces the cutter can reach: a face opened by the tool radius
    (eroded, then grown back). Where a run-out face wraps round a sliver of the part too narrow for
    the cutter (the 3 mm drawer-front lip beside its side dados), tracing the raw face would cut
    the sliver away; the opened face stops at the sliver's wall instead."""
    r = T2["dia"] / 2
    out = []
    for (cl, names), f in zip(base, faces):
        if len(f.Wires) == 1:    # no island: the profile's own inside offset already stays clear
            out.append((cl, names))
            continue
        opened = f.makeOffset2D(-r, 0).makeOffset2D(r, 0)
        o = doc.addObject("Part::Feature", "%s_FinishFace" % label)
        o.Shape = Part.Compound(opened.Faces) if len(opened.Faces) > 1 else opened.Faces[0]
        folder.addObject(o)
        if o.ViewObject:
            o.ViewObject.Visibility = False
        out.append((o, ["Face%d" % (k + 1) for k in range(len(opened.Faces))]))
    return out


def finish_profile(job, tc, label, base, side, start, final, holes=False):
    """One full-depth wall pass, climb (CW outside, CCW inside with an M3 spindle)."""
    op = PR.Create("Profile", parentJob=job)
    op.Label = label
    op.Base = base
    op.ToolController = tc
    op.Side = side
    op.Direction = "CW" if side == "Outside" else "CCW"
    op.processHoles = holes    # pockets: islands left in the face get their walls finished too
    op.processPerimeter = True
    if hasattr(op, "HandleMultipleFeatures"):
        op.HandleMultipleFeatures = "Individually"
    set_depths(op, start, final, start - final)
    op.OffsetExtra = 0.0
    edit_panel(op, ProfileGui.Command)
    return op


def build(name, start_number=1):
    """Build one job. Returns a summary dict. Saves nothing; call save() after."""
    spec = JOBS[name]
    model = App.getDocument(MODEL)
    model.Dims.DoorOpen = 0.0
    model.Dims.DrawerOpen = 0.0
    model.recompute()
    doc = get_doc(spec["doc"])
    App.setActiveDocument(doc.Name)
    Gui.ActiveDocument = Gui.getDocument(doc.Name)
    remove_job(doc, name)
    thick = spec["thick"]
    parts, (length, width) = nest(spec["columns"], model, spec.get("place"), spec.get("edge_y"))
    if name in PANELS_IN:
        parts, (length, width) = centre_on_panel(name, parts)

    folder = doc.addObject("App::DocumentObjectGroup", name + "_Parts")
    models, cuts = [], []
    for label, body, pl, s in parts:
        assert abs(s.BoundBox.ZLength - thick) < 1e-6, (label, s.BoundBox.ZLength, thick)
        o = doc.addObject("Part::Feature", "%s_%s" % (name, label))
        o.Shape = s
        folder.addObject(o)
        models.append(o)
        removed = removed_volumes(model, body) if isinstance(body, str) else []
        inv = pl.inverse()
        groups = {}
        for z, f in floors(s):
            for sol in region(s, f, z).Solids:
                bottom = [g for g in sol.Faces if abs(g.BoundBox.ZMax - z) < 1e-6 and abs(g.BoundBox.ZMin - z) < 1e-6]
                if not bottom or max(bottom, key=lambda a: a.Area).common(f).Area < 1.0:
                    continue    # spill from the grown outline into a neighbouring cut
                g = sol.copy()
                g.Placement = inv.multiply(g.Placement)
                feat = feature_name(g, removed)
                groups.setdefault((feat, round(z, 3)), []).append(sol)
        for w in through_holes(s):
            sol = w.extrude(V(0, 0, thick))
            g = sol.copy()
            g.Placement = inv.multiply(g.Placement)
            groups.setdefault((feature_name(g, removed, "Hole"), -THROUGH), []).append(sol)
        for (feat, z), sols in groups.items():
            objs = []
            for k, sol in enumerate(sols):
                c = doc.addObject("Part::Feature", "%s_%s_%s_%d" % (name, label, feat, k + 1))
                c.Shape = sol
                folder.addObject(c)
                objs.append(c)
            cuts.append(dict(part=label, feat=feat, z=z, objs=objs))

    bases = models + [c for cut in cuts for c in cut["objs"]]
    job = PJ.Create("Job", bases)    # CAM commands look for names starting with Job
    job.Label = name
    if job.Label != name:
        raise RuntimeError("label %s is taken (got %s): save and reopen the document, then rebuild" % (name, job.Label))
    job.ViewObject.Proxy = JobGui.ViewProvider(job.ViewObject)
    clones = dict(zip([b.Name for b in bases], job.Model.Group))
    old = job.Stock
    job.Stock = PStock.CreateBox(job, V(length, width, thick), Placement())
    if old:
        doc.removeObject(old.Name)
    tc = controller(job)
    for extra in job.Tools.Group[1:]:
        job.Proxy.removeToolController(extra) if hasattr(job.Proxy, "removeToolController") else None

    # pockets: part by part in nest order, deeper floors after shallower ones, holes last
    order = {p[0]: i for i, p in enumerate(parts)}
    cuts.sort(key=lambda c: (order[c["part"]], c["z"] < 0, -c["z"]))
    n = start_number
    ops = []
    for cut in cuts:
        op = PS.Create("Pocket", parentJob=job)
        label = "%02d_T2_Pocket_%s_%s" % (n, cut["part"], cut["feat"])
        op.Label = label + "_base"
        base = []
        faces = []
        for o in cut["objs"]:
            cl = clones[o.Name]
            zf = 0.0 if cut["z"] < 0 else cut["z"]
            names = face_names_at(cl.Shape, zf)
            fn = max(names, key=lambda k: cl.Shape.getElement(k).Area)
            base.append((cl, [fn]))
            faces.append(cl.Shape.getElement(fn))
        width = narrowest(faces)
        slot = width <= SLOT_MAX
        stock = min(FINISH, max(0.0, (width - T2["dia"]) / 2 - 0.02))
        op.Base = base
        op.ToolController = tc
        set_depths(op, thick, cut["z"], equal_step(thick - cut["z"], STEP_SLOT if slot else STEP_POCKET))
        for prop in ("ClearingPattern", "OffsetPattern"):
            if hasattr(op, prop):
                setattr(op, prop, "Offset")
        op.StepOver = STEPOVER
        op.CutMode = "Climb"
        op.ExtraOffset = stock
        op.UseOutline = False
        edit_panel(op, PocketGui.Command)
        doc.recompute()
        ramp = add_ramp(job, op)
        ramp.Label = label
        drop_from_list(job, op)
        ops.append(dict(label=label, op=ramp.Name, part=cut["part"], feat=cut["feat"], final=cut["z"],
                        kind="Pocket", slot=slot, width=round(width, 2), stock=round(stock, 3),
                        step=round(op.StepDown.Value, 3)))
        n += 1
        fin = finish_profile(job, tc, "%02d_T2_Pocket_%s_%s_Finish" % (n, cut["part"], cut["feat"]),
                             finish_base(doc, folder, label, base, faces), "Inside", thick, cut["z"],
                             holes=True)
        ops.append(dict(label=fin.Label, op=fin.Name, part=cut["part"], feat=cut["feat"] + "Finish",
                        final=cut["z"], kind="PocketFinish"))
        n += 1

    for (label, body, pl, s), m in zip(parts, models):
        c = clones[m.Name]
        z = 0.0 if abs(outline_face(c.Shape).BoundBox.ZMin) < 1e-6 else thick
        names = face_names_at(c.Shape, z)
        best = max(names, key=lambda k: Part.Face(c.Shape.getElement(k).OuterWire).Area)
        op = PR.Create("Profile", parentJob=job)
        op.Label = "%02d_T2_Profile_%s_base" % (n, label)
        op.Base = [(c, [best])]
        op.ToolController = tc
        op.Side = "Outside"
        op.Direction = "CW"
        op.processHoles = False
        op.processPerimeter = True
        set_depths(op, thick, -THROUGH, equal_step(thick + THROUGH, STEP_PROFILE))
        op.OffsetExtra = FINISH
        edit_panel(op, ProfileGui.Command)
        doc.recompute()
        # Profile -> Tags -> Ramp: the tags sit on the flat profile (they need one flat bottom loop,
        # which a ramped path no longer has), the ramp entry goes on top of the tagged path.
        dress = Tags.Create(op)
        dress.ViewObject.Proxy = TagsGui.PathDressupTagViewProvider(dress.ViewObject)
        dress.Label = "%02d_T2_Profile_%s_tags" % (n, label)
        dress.Height = TAB_H
        dress.Width = TAB_W
        doc.recompute()
        ramp = add_ramp(job, dress)
        ramp.Label = "%02d_T2_Profile_%s_outline" % (n, label)
        # The dressups need their bases, so the plain profile and the tags leave the list instead:
        # posted as well, they would cut twice (and the plain profile would cut the tabs away).
        drop_from_list(job, op, dress)
        ops.append(dict(label=ramp.Label, op=ramp.Name, part=label, feat="outline", final=-THROUGH,
                        kind="Profile", step=round(op.StepDown.Value, 3)))
        n += 1
        fin = finish_profile(job, tc, "%02d_T2_Profile_%s_outline_FinishBase" % (n, label), [(c, [best])],
                             "Outside", thick, -THROUGH)
        doc.recompute()
        fdress = Tags.Create(fin)
        fdress.ViewObject.Proxy = TagsGui.PathDressupTagViewProvider(fdress.ViewObject)
        fdress.Label = "%02d_T2_Profile_%s_outline_Finish" % (n, label)
        fdress.Height = TAB_H
        fdress.Width = TAB_W
        drop_from_list(job, fin)
        ops.append(dict(label=fdress.Label, op=fdress.Name, part=label, feat="outlineFinish", final=-THROUGH,
                        kind="ProfileFinish", rough=ramp.Name))
        n += 1

    doc.recompute()
    refresh_tabs(doc, name)
    folder.ViewObject.Visibility = False
    for b in bases:
        b.ViewObject.Visibility = False
    set_post(job, thick)
    doc.recompute()
    return dict(job=job.Name, doc=doc.Name, blank=(length, width, thick), ops=ops,
                parts=[(p[0], [round(v, 1) for v in (p[3].BoundBox.XMin, p[3].BoundBox.YMin,
                                                     p[3].BoundBox.XLength, p[3].BoundBox.YLength)]) for p in parts])


def find_job(doc, name):
    return [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path")
            and o.Label == name][0]


def refresh_tabs(doc, name, count=None):
    """Tabs are fixed X/Y points: regenerate them after any part moves. Each finish profile gets the
    tab positions of the roughing profile before it, so the same tabs hold the part through both."""
    spec = JOBS.get(name, {})
    count = count or spec.get("tabs", TABS)
    job = find_job(doc, name)
    tags = [TabSpacing.tags_of(o) for o in job.Operations.Group]
    tags = [t for t in tags if t is not None]
    rough = [t for t in tags if not t.Label.endswith("_Finish")]
    # 6 mm tabs on the 6.35 mm bottom would leave only 0.55 mm to cut at each tab: keep half thickness
    tab_h = spec.get("tab_h", TAB_H if name.startswith("J12") else TAB_H_J6)
    for t in tags:
        t.Height = tab_h
        t.Width = TAB_W
    # cutter-path outline (job X/Y) of every part's profile, to find edges that face another part
    loops = {}
    for t in rough:
        w = TabSpacing.bottom_wire(TabSpacing.flat_op(t))
        if w is not None:
            loops[t.Name] = w.BoundBox
    outer_only = name in PANELS_IN and len(loops) > 1

    def facing(t, q):
        # a tab facing another part: its footprint would sit in the shared channel, which both cutter
        # paths clear, so it would hold nothing
        for nm, bb in loops.items():
            if nm == t.Name:
                continue
            dx = max(bb.XMin - q.x, 0, q.x - bb.XMax)
            dy = max(bb.YMin - q.y, 0, q.y - bb.YMax)
            if (dx * dx + dy * dy) ** 0.5 < TIGHT_GAP + TAB_W:
                return True
        return False

    for t in rough:
        # the ramp leaves no single flat bottom loop, so tags can't be generated on it: generate them
        # on a throw-away Tags dressup on the flat Profile underneath and copy the X/Y points up
        flat = t.Base
        while isinstance(getattr(flat, "Base", None), App.DocumentObject):
            flat = flat.Base
        n = count
        while True:
            tmp = doc.addObject("Path::FeaturePython", "TmpTags")
            Tags.ObjectTagDressup(tmp, flat)
            tmp.Base = flat
            tmp.Height = tab_h
            tmp.Width = TAB_W
            tmp.Proxy.setup(tmp)
            tmp.Proxy.generateTags(tmp, n)
            pos = list(tmp.Positions)
            doc.removeObject(tmp.Name)
            if not outer_only:
                break
            keep = [q for q in pos if not facing(t, q)]
            if len(keep) >= count or n > 4 * count:
                # spread the kept tabs: take count of them evenly by index round the loop
                pos = [keep[int(i * len(keep) / count)] for i in range(count)] if len(keep) > count else keep
                break
            n += 2
        t.Proxy.pathData = None
        t.Positions = pos
        t.Disabled = []
    doc.recompute()
    # neighbouring parts: slide tabs along straight runs until they are 1 in clear of each other
    avoid = []
    for op in job.Operations.Group:
        b = op
        while not hasattr(b, "FinalDepth") and isinstance(getattr(b, "Base", None), App.DocumentObject):
            b = b.Base
        if hasattr(b, "StepOver") and b.FinalDepth.Value < -0.2 + tab_h:
            for cl, names in b.Base:
                for nm in names:
                    f = cl.Shape.getElement(nm).copy()
                    f.translate(V(0, 0, -f.BoundBox.ZMin))
                    avoid.append(f)
    moves, stuck = TabSpacing.stagger(job, avoid, clear=TabSpacing.STAGGER) if spec.get("stagger", True) else ([], [])
    if stuck:
        print("tabs not cleared:", stuck)
    for t in rough:
        t.Proxy.pathData = None
    doc.recompute()
    for t in tags:
        if t.Label.endswith("_Finish"):
            src = [r for r in rough if r.Label.split("_")[3] == t.Label.split("_")[3]][0]
            # the finish path runs 0.3 mm outside (or inside) the roughing path: move each roughing tab
            # point onto the nearest point of the finish path's bottom loop so the dressup accepts it
            t.Proxy.pathData = None
            t.Proxy.setup(t)
            wire = t.Proxy.pathData.baseWire
            pos = []
            for q in src.Positions:
                near = wire.distToShape(Part.Vertex(V(q.x, q.y, wire.BoundBox.ZMin)))[1][0][0]
                pos.append(V(near.x, near.y, 0))
            t.Positions = pos
            t.Disabled = []
    doc.recompute()
    return [(t.Label, len(t.Positions), list(t.Disabled)) for t in tags]


def post_args(thick):
    safe = (thick + SAFE_ABOVE) / 25.4
    pre = "G17 G54 G40 G80 G90 G94 G20\\nG0 Z%.4f" % safe
    post = "G0 Z%.4f\\nM05\\nG17 G54 G90 G80 G40\\nM30" % safe
    return ('--no-show-editor --no-tlo --inches --precision=4 --preamble="%s" --postamble="%s"' % (pre, post))


def set_post(job, thick):
    job.PostProcessor = "refactored_masso_g3"
    job.PostProcessorArgs = post_args(thick)
    job.OrderOutputBy = "Operation"
    job.SplitOutput = True
    job.PostProcessorOutputFile = os.path.join(OUT_DIR, "%j.nc")


def save(name):
    doc = get_doc(JOBS[name]["doc"])
    doc.save()
    return doc.FileName


def build_all():
    out = {}
    for name in JOBS:
        out[name] = globals()[JOBS[name]["builder"]](name) if JOBS[name].get("builder") else build(name)
        save(name)
    return out


def v_controller(job):
    """T3, the 30 deg V-bit, as a second tool controller of the job."""
    from Path.Tool.toolbit import ToolBit
    import Path.Tool.Controller as TCm
    doc = job.Document
    tb = ToolBit.from_shape_id("v-bit", T3["label"])
    tool = tb.attach_to_doc(doc)
    for prop, val in (("CuttingEdgeAngle", "%g deg" % T3["angle"]), ("Diameter", "%g mm" % T3["dia"]),
                      ("ShankDiameter", "%g mm" % T3["dia"]), ("TipDiameter", "0 mm"), ("Flutes", 2),
                      ("CuttingEdgeHeight", "%g mm" % (T3["dia"] / 2 / math.tan(math.radians(T3["angle"] / 2)))),
                      ("Length", "40 mm")):
        if hasattr(tool, prop):
            setattr(tool, prop, val)
    tc = TCm.Create("%s %s" % (T3["label"], job.Label), tool=tool, toolNumber=T3["num"])
    job.Proxy.addToolController(tc)
    tc.HorizFeed = "%g mm/min" % T3["feed"]
    tc.VertFeed = "%g mm/min" % T3["plunge"]
    tc.HorizRapid = "5000 mm/min"
    tc.VertRapid = "2000 mm/min"
    tc.SpindleSpeed = T3["rpm"]
    tc.SpindleDir = "Forward"
    return tc


def v_groove_gcode(lines_xy, thick, stop):
    """G-code (mm, feeds in mm/s as FreeCAD stores them) for straight V-grooves: every line from
    thick down to stop in equal passes of at most V_STEP, cutting back and forth along the line."""
    n = max(1, int(math.ceil((thick - stop) / V_STEP - 1e-6)))
    zs = [thick - (thick - stop) * (i + 1) / n for i in range(n)]
    safe = thick + SAFE_ABOVE
    f, fz = T3["feed"] / 60.0, T3["plunge"] / 60.0
    g = ["G0 Z%.4f" % safe]
    x = None
    for x0, x1, y in lines_xy:
        # start each groove at the end nearer to where the last one finished: least travel
        a, b = (x0, x1) if x is None or abs(x - x0) <= abs(x - x1) else (x1, x0)
        g.append("G0 X%.4f Y%.4f" % (a, y))
        g.append("G0 Z%.4f" % (thick + 1.0))
        x = a
        for z in zs:
            g.append("G1 Z%.4f F%.4f" % (z, fz))
            x = b if x == a else a
            g.append("G1 X%.4f Y%.4f F%.4f" % (x, y, f))
        g.append("G0 Z%.4f" % safe)
    return g


def build_mat(name="J7_SlatMat"):
    """The canvas-backed slat mat: V-grooves with T3, then a T2 trim to the slat length and door width.
    Canvas down on the spoilboard, so Z = canvas thickness is the underside of the wood."""
    import Path.Op.Custom as CU
    import Path.Op.Gui.Custom as CustomGui
    model = App.getDocument(MODEL)
    d = _dims(model)
    doc = get_doc(CAM_DOC)
    App.setActiveDocument(doc.Name)
    Gui.ActiveDocument = Gui.getDocument(doc.Name)
    remove_job(doc, name)
    L, pitch, n = d.SlatLen.Value, d.SlatPitch.Value, int(d.SlatCount)
    canvas = d.CanvasT.Value
    thick = d.SlatThick.Value + canvas
    W = n * pitch
    length, width = L + 2 * GAP, W + 2 * GAP
    stop = canvas + V_ABOVE_CANVAS
    folder = doc.addObject("App::DocumentObjectGroup", name + "_Parts")
    mat = doc.addObject("Part::Feature", "%s_Mat" % name)
    mat.Shape = Part.makeBox(L, W, thick, V(GAP, GAP, 0))
    folder.addObject(mat)
    # one line per slat joint, run 5 mm past each end into the waste
    lines_xy = [(GAP - 5, GAP + L + 5, GAP + k * pitch) for k in range(1, n)]
    lines = [Part.LineSegment(V(x0, y, thick), V(x1, y, thick)).toShape() for x0, x1, y in lines_xy]
    vl = doc.addObject("Part::Feature", "%s_VLines" % name)
    vl.Shape = Part.Compound(lines)
    folder.addObject(vl)
    job = PJ.Create("Job", [mat, vl])
    job.Label = name
    if job.Label != name:
        raise RuntimeError("label %s is taken (got %s): save and reopen the document, then rebuild" % (name, job.Label))
    job.ViewObject.Proxy = JobGui.ViewProvider(job.ViewObject)
    clones = dict(zip([mat.Name, vl.Name], job.Model.Group))
    old = job.Stock
    job.Stock = PStock.CreateBox(job, V(length, width, thick), Placement())
    if old:
        doc.removeObject(old.Name)
    tc2 = controller(job)
    # Every op is created while the job has only T2: with two tool controllers, op creation opens a
    # "choose a tool controller" dialog (that is what stalled FreeCAD on 2026-12-04). T3 is added last.
    ops = []
    # The V-grooves are a Custom op: plain G-code straight along each joint line (simpler and
    # predictable). Each line is cut in equal passes, back and forth, entering and leaving in
    # the waste past the mat ends; Z stops V_ABOVE_CANVAS over the canvas.
    eng = CU.Create("Custom", parentJob=job)
    eng.Label = "01_T3_VGroove_Mat_joints"
    eng.Source = "Text"
    eng.Gcode = v_groove_gcode(lines_xy, thick, stop)
    edit_panel(eng, CustomGui.Command)
    ops.append(dict(label=eng.Label, op=eng.Name, part="Mat", feat="VGroove", final=stop, kind="VGroove",
                    step=round((thick - stop) / max(1, math.ceil((thick - stop) / V_STEP - 1e-6)), 3)))
    c = clones[mat.Name]
    best = max(face_names_at(c.Shape, thick), key=lambda k: c.Shape.getElement(k).Area)
    op = PR.Create("Profile", parentJob=job)
    op.Label = "02_T2_Profile_Mat_trim_base"
    op.Base = [(c, [best])]
    op.ToolController = tc2
    op.Side = "Outside"
    op.Direction = "CW"
    op.processHoles = False
    op.processPerimeter = True
    set_depths(op, thick, stop, equal_step(thick - stop, STEP_PROFILE))
    op.OffsetExtra = FINISH
    edit_panel(op, ProfileGui.Command)
    doc.recompute()
    ramp = add_ramp(job, op)
    ramp.Label = "02_T2_Profile_Mat_trim"
    drop_from_list(job, op)
    ops.append(dict(label=ramp.Label, op=ramp.Name, part="Mat", feat="trim", final=stop, kind="Profile",
                    step=round(op.StepDown.Value, 3)))
    fin = finish_profile(job, tc2, "03_T2_Profile_Mat_trim_Finish", [(c, [best])], "Outside", thick, stop)
    ops.append(dict(label=fin.Label, op=fin.Name, part="Mat", feat="trimFinish", final=stop, kind="ProfileFinish"))
    tc3 = v_controller(job)
    eng.ToolController = tc3
    folder.ViewObject.Visibility = False
    mat.ViewObject.Visibility = False
    vl.ViewObject.Visibility = False
    set_post(job, thick)
    doc.recompute()
    return dict(job=job.Name, doc=doc.Name, blank=(length, width, thick), ops=ops,
                parts=[("Mat", [GAP, GAP, L, W])])

# 2026-12-10 design change (Max): bigger box, Back set 1in in, tambour runs over the Back's top
# edge, down behind it, then forward under the shelf to the drawer back. Pulling the drawer opens
# the lid 1:1; the box is made deep enough for the drawer travel to equal the lid travel.
#
# Run with freecadcmd (or the FreeCAD console). It edits and saves BreadBox_param_v2.FCStd.
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\design_changes\2026-12-10_lid_drawer_link.py').read())"

import math
import FreeCAD as App
import Part
import Sketcher
from FreeCAD import Vector as V

DOC = r"D:\projects\breadbox\BreadBox_param_v2.FCStd"
doc = App.openDocument(DOC)
dims = doc.getObjectsByLabel("Dims")[0]


def obj(label):
    return doc.getObjectsByLabel(label)[0]


def add(name, typ, group, value=None, expr=None, doc_="" ):
    if name not in dims.PropertiesList:
        dims.addProperty(typ, name, group, doc_)
    if value is not None:
        setattr(dims, name, value)
    if expr is not None:
        dims.setExpression(name, expr)


L = "App::PropertyLength"
D = "App::PropertyDistance"

# ---- sizes: +4in wide, +1in high; depth follows the drawer travel -------------------------------
dims.Width = 354.0 + 101.6
dims.Height = 301.0 + 25.4

# ---- new dims -------------------------------------------------------------------------------------
add("BackInset", L, "Box", 25.4, doc_="Rear edge of the sides to the back face of the Back")
add("BackY", D, "Box", expr="Depth - BackInset - Wall", doc_="Front face of the Back")
add("BackTopZ", D, "Box", expr="BendZ", doc_="Top edge of the Back (under the tambour bend)")
add("LowBendRadius", L, "Tambour", 17.0, doc_="Groove centre radius where the tambour turns forward at the bottom")
add("PathLowR", D, "Tambour", expr="LowBendRadius - SlatInset")
add("LowBendRInner", D, "Tambour", expr="LowBendRadius - GrooveWidth / 2")
add("LinkZ", D, "Tambour", expr="DrawerH / 2 + 4 mm", doc_="Height of the tambour path where it runs forward to the drawer")
add("LinkGrooveZ", D, "Tambour", expr="LinkZ + GrooveWidth / 2 - SlatInset", doc_="Upper wall of the link groove")
add("LowBendZ", D, "Tambour", expr="LinkZ + PathLowR")
add("LowBendArc", D, "Tambour", expr="PathLowR * pi / 2")
add("LinkGap", L, "Tambour", 2.0, doc_="Drawer side ends to the tail slat, drawer closed")
add("LinkRun", D, "Tambour", expr="2 * SlatPitch + LinkGap", doc_="Straight run behind the closed drawer")
add("LinkY0", D, "Tambour", expr="PathBackY - PathLowR", doc_="Where the tambour path turns level")
add("DrawerKeep", L, "Drawer", 50.0, doc_="Drawer length still in the box at full pull")
add("LinkEndY", D, "Tambour", expr="DrawerKeep", doc_="Front end of the link groove (stops the drawer)")
add("TailS", D, "Tambour", expr="PathRun + PathArc + DropArc + TopRun + BendArc + BackRun + LowBendArc + LinkRun - LinkGap",
    doc_="Path length available for the door with the drawer closed")
add("ClipW", L, "Tambour", 100.0, doc_="Width of the block joining the tail slat to the drawer back")
add("ClipH", L, "Tambour", 14.0)

# ---- re-derived dims ------------------------------------------------------------------------------
dims.setExpression("Depth", "DoorMaxTravel + DrawerKeep + LinkRun + PathLowR + SlatInset + BackInset / 2")
dims.setExpression("PathBackY", "Depth - BackInset / 2 - SlatInset")
dims.setExpression("BackRun", "BendZ - LowBendZ")
dims.setExpression("TrackLength", "PathRun + PathArc + DropArc + TopRun + BendArc + BackRun + LowBendArc + LinkY0 - LinkEndY")
dims.setExpression("SlatCount", "floor(TailS / SlatPitch)")
dims.setExpression("DrawerD", "LinkY0 - LinkRun - FrontT - DrawerInset")
dims.setExpression("DrawerOpen", "DoorOpen * DoorMaxTravel")
doc.recompute()

# ---- Back, Shelf, Top, side dados -----------------------------------------------------------------
obj("Back").setExpression(".Placement.Base.y", "Dims.BackY")
obj("BackSketch").setExpression(".AttachmentOffset.Base.z", "Dims.BayHeight")
obj("BackPad").setExpression("Length", "Dims.BackTopZ - Dims.BayHeight")
obj("ShelfSketch").setExpression(".Constraints.SizeD", "Dims.BackY + Dims.ShelfDadoDepth")
for s in ("SideLeftDadoSketch", "SideRightDadoSketch"):
    obj(s).setExpression(".Constraints.SizeW", "Dims.BackY + Dims.ShelfDadoDepth + Dims.DadoRunout - Dims.ShelfDadoStop")
obj("TopSketch").setExpression(".Constraints.SizeH", "Dims.Depth - Dims.TopRadius")
doc.recompute()


# ---- tambour path and grooves ---------------------------------------------------------------------
def g(e):
    q = dims.evalExpression(e)
    return float(getattr(q, "Value", q))


def chain(off):
    """Path offset `off` toward the outside of the bends (0 = path). Returns geometry list:
    0 front line, 1 top arc, 2 drop arc, 3 top run, 4 bend over Back, 5 drop behind Back,
    6 low bend, 7 link run."""
    floor = g("UpperFloorZ - ToolDia / 2") if off else g("UpperFloorZ")
    cy, cz = g("TopRadius"), g("ArcZ")
    R1, R2, R4, R6 = (g(e) + off for e in ("PathR", "PathDropR", "PathBendR", "PathLowR"))
    da = math.asin((g("TrackTopZ") - cz - g("PathDropR")) / (g("PathR") - g("PathDropR")))
    dy, dz = g("DropY"), g("DropZ")
    by, bz = g("BendY"), g("BendZ")
    lz = g("LowBendZ")
    ly = g("PathBackY") - g("PathLowR")
    end = g("LinkEndY")
    py = cy - R1
    return [
        Part.LineSegment(V(py, floor, 0), V(py, cz, 0)),
        Part.ArcOfCircle(Part.Circle(V(cy, cz, 0), V(0, 0, 1), R1), math.pi - da, math.pi),
        Part.ArcOfCircle(Part.Circle(V(dy, dz, 0), V(0, 0, 1), R2), math.pi / 2, math.pi - da),
        Part.LineSegment(V(dy, dz + R2, 0), V(by, bz + R4, 0)),
        Part.ArcOfCircle(Part.Circle(V(by, bz, 0), V(0, 0, 1), R4), 0, math.pi / 2),
        Part.LineSegment(V(by + R4, bz, 0), V(by + R4, lz, 0)),
        Part.ArcOfCircle(Part.Circle(V(ly, lz, 0), V(0, 0, 1), R6), 1.5 * math.pi, 2 * math.pi),
        Part.LineSegment(V(ly, lz - R6, 0), V(end, lz - R6, 0)),
    ]


def chain_constraints(b):
    """Tangent chain + H/V for a chain starting at geometry index b."""
    c = [
        Sketcher.Constraint("Tangent", b + 0, 2, b + 1, 2),
        Sketcher.Constraint("Tangent", b + 1, 1, b + 2, 2),
        Sketcher.Constraint("Tangent", b + 2, 1, b + 3, 1),
        Sketcher.Constraint("Tangent", b + 3, 2, b + 4, 2),
        Sketcher.Constraint("Tangent", b + 4, 1, b + 5, 1),
        Sketcher.Constraint("Tangent", b + 5, 2, b + 6, 2),
        Sketcher.Constraint("Tangent", b + 6, 1, b + 7, 1),
        Sketcher.Constraint("Vertical", b + 0),
        Sketcher.Constraint("Horizontal", b + 3),
        Sketcher.Constraint("Vertical", b + 5),
        Sketcher.Constraint("Horizontal", b + 7),
    ]
    return c


def named(sk, c, name, expr):
    i = sk.addConstraint(c)
    sk.renameConstraint(i, name)
    sk.setExpression(".Constraints." + name, expr)


def reset(sk):
    for p, _ in list(sk.ExpressionEngine):
        if p.startswith(".Constraints."):
            sk.setExpression(p, None)
    sk.deleteAllGeometry()


# TambourPath (open chain)
tp = obj("TambourPath")
reset(tp)
tp.addGeometry(chain(0.0), False)
tp.addConstraint(chain_constraints(0))
named(tp, Sketcher.Constraint("DistanceY", -1, 1, 0, 1, g("UpperFloorZ")), "FloorZ", "Dims.UpperFloorZ")
named(tp, Sketcher.Constraint("DistanceX", -1, 1, 1, 3, g("TopRadius")), "CenterY", "Dims.TopRadius")
named(tp, Sketcher.Constraint("DistanceY", -1, 1, 1, 3, g("ArcZ")), "CenterZ", "Dims.ArcZ")
named(tp, Sketcher.Constraint("Radius", 1, g("PathR")), "Radius", "Dims.PathR")
named(tp, Sketcher.Constraint("Radius", 2, g("PathDropR")), "DropRadius", "Dims.PathDropR")
named(tp, Sketcher.Constraint("DistanceY", -1, 1, 3, 1, g("TrackTopZ")), "TrackTopZ", "Dims.TrackTopZ")
named(tp, Sketcher.Constraint("Radius", 4, g("PathBendR")), "BendRadius", "Dims.PathBendR")
named(tp, Sketcher.Constraint("DistanceX", -1, 1, 4, 3, g("BendY")), "BendCenterY", "Dims.BendY")
named(tp, Sketcher.Constraint("Radius", 6, g("PathLowR")), "LowRadius", "Dims.PathLowR")
named(tp, Sketcher.Constraint("DistanceY", -1, 1, 7, 1, g("LinkZ")), "LinkZ", "Dims.LinkZ")
named(tp, Sketcher.Constraint("DistanceX", -1, 1, 7, 2, g("LinkEndY")), "LinkEndY", "Dims.LinkEndY")


# Groove sketches: inner wall (toward the bend centres) and outer wall, closed by two caps.
def groove(sk):
    reset(sk)
    inner_off = -(g("GrooveWidth") / 2 - g("SlatInset"))       # -0.26: inner wall inside the path
    outer_off = g("SlatInset") + g("GrooveWidth") / 2          # +8.14
    # radii grow outward; for the straight segments the offset is applied by moving the lines.
    def offset_chain(off):
        geo = chain(0.0)
        out = []
        cy, cz = g("TopRadius"), g("ArcZ")
        floor = g("UpperFloorZ - ToolDia / 2")
        da = math.asin((g("TrackTopZ") - cz - g("PathDropR")) / (g("PathR") - g("PathDropR")))
        R1, R2, R4, R6 = (g(e) - off for e in ("PathR", "PathDropR", "PathBendR", "PathLowR"))
        # off here is measured toward the bend centres (positive = inward)
        dy, dz, by, bz = g("DropY"), g("DropZ"), g("BendY"), g("BendZ")
        ly, lz, end = g("PathBackY") - g("PathLowR"), g("LowBendZ"), g("LinkEndY")
        return [
            Part.LineSegment(V(cy - R1, floor, 0), V(cy - R1, cz, 0)),
            Part.ArcOfCircle(Part.Circle(V(cy, cz, 0), V(0, 0, 1), R1), math.pi - da, math.pi),
            Part.ArcOfCircle(Part.Circle(V(dy, dz, 0), V(0, 0, 1), R2), math.pi / 2, math.pi - da),
            Part.LineSegment(V(dy, dz + R2, 0), V(by, bz + R4, 0)),
            Part.ArcOfCircle(Part.Circle(V(by, bz, 0), V(0, 0, 1), R4), 0, math.pi / 2),
            Part.LineSegment(V(by + R4, bz, 0), V(by + R4, lz, 0)),
            Part.ArcOfCircle(Part.Circle(V(ly, lz, 0), V(0, 0, 1), R6), 1.5 * math.pi, 2 * math.pi),
            Part.LineSegment(V(ly, lz - R6, 0), V(end, lz - R6, 0)),
        ]
    inner = offset_chain(-inner_off)   # 0.26 toward the centres
    outer = offset_chain(-outer_off)   # 8.14 away from the centres
    sk.addGeometry(inner, False)       # 0..7
    sk.addGeometry(outer, False)       # 8..15
    i0, o0 = inner[0].StartPoint, outer[0].StartPoint
    i7, o7 = inner[7].EndPoint, outer[7].EndPoint
    sk.addGeometry(Part.LineSegment(o0, i0), False)   # 16 start cap
    sk.addGeometry(Part.LineSegment(i7, o7), False)   # 17 end cap
    cons = chain_constraints(0) + chain_constraints(8)
    cons += [Sketcher.Constraint("Coincident", 16, 2, 0, 1), Sketcher.Constraint("Coincident", 16, 1, 8, 1),
             Sketcher.Constraint("Coincident", 17, 1, 7, 2), Sketcher.Constraint("Coincident", 17, 2, 15, 2),
             Sketcher.Constraint("Horizontal", 16), Sketcher.Constraint("Vertical", 17)]
    for a in (1, 2, 4, 6):
        cons.append(Sketcher.Constraint("Coincident", a, 3, a + 8, 3))
    sk.addConstraint(cons)
    named(sk, Sketcher.Constraint("DistanceY", -1, 1, 0, 1, i0.y), "FloorZ", "Dims.UpperFloorZ - Dims.ToolDia / 2")
    named(sk, Sketcher.Constraint("DistanceX", -1, 1, 1, 3, g("TopRadius")), "CenterY", "Dims.TopRadius")
    named(sk, Sketcher.Constraint("DistanceY", -1, 1, 1, 3, g("ArcZ")), "CenterZ", "Dims.ArcZ")
    named(sk, Sketcher.Constraint("Radius", 1, inner[1].Radius), "RInner", "Dims.GrooveRInner")
    named(sk, Sketcher.Constraint("Radius", 9, outer[1].Radius), "ROuter", "Dims.GrooveROuter")
    named(sk, Sketcher.Constraint("Radius", 2, inner[2].Radius), "DropRInner", "Dims.DropRInner")
    named(sk, Sketcher.Constraint("DistanceY", -1, 1, 3, 1, inner[3].StartPoint.y), "TopRunZ",
          "Dims.TopZ - Dims.TopClear - Dims.TrackInset - Dims.GrooveWidth / 2")
    named(sk, Sketcher.Constraint("Radius", 4, inner[4].Radius), "BendRInner", "Dims.BendRInner")
    named(sk, Sketcher.Constraint("DistanceX", -1, 1, 4, 3, g("BendY")), "BendCenterY", "Dims.BendY")
    named(sk, Sketcher.Constraint("Radius", 6, inner[6].Radius), "LowRInner", "Dims.LowBendRInner")
    named(sk, Sketcher.Constraint("DistanceY", -1, 1, 7, 1, inner[7].StartPoint.y), "LinkZ", "Dims.LinkGrooveZ")
    named(sk, Sketcher.Constraint("DistanceX", -1, 1, 7, 2, g("LinkEndY")), "LinkEndY", "Dims.LinkEndY")


for s in ("SideLeftGrooveSketch", "SideRightGrooveSketch"):
    groove(obj(s))

for n in ("BackEndZ",):
    if n in dims.PropertiesList:
        dims.removeProperty(n)
doc.recompute()

# ---- clip joining the tail slat to the drawer back -------------------------------------------------
if not doc.getObjectsByLabel("TailClip"):
    body = doc.addObject("PartDesign::Body", "TailClip")
    sk = body.newObject("Sketcher::SketchObject", "TailClipSketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]   # XY plane
    sk.MapMode = "FlatFace"
    sk.addGeometry([Part.LineSegment(V(0, 0, 0), V(100, 0, 0)), Part.LineSegment(V(100, 0, 0), V(100, 30, 0)),
                    Part.LineSegment(V(100, 30, 0), V(0, 30, 0)), Part.LineSegment(V(0, 30, 0), V(0, 0, 0))], False)
    sk.addConstraint([Sketcher.Constraint("Coincident", 0, 2, 1, 1), Sketcher.Constraint("Coincident", 1, 2, 2, 1),
                      Sketcher.Constraint("Coincident", 2, 2, 3, 1), Sketcher.Constraint("Coincident", 3, 2, 0, 1),
                      Sketcher.Constraint("Horizontal", 0), Sketcher.Constraint("Horizontal", 2),
                      Sketcher.Constraint("Vertical", 1), Sketcher.Constraint("Vertical", 3),
                      Sketcher.Constraint("Coincident", 0, 1, -1, 1)])
    named(sk, Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 100), "SizeW", "Dims.ClipW")
    named(sk, Sketcher.Constraint("DistanceY", 1, 1, 1, 2, 30), "SizeD",
          "Dims.DrawerBackInset + Dims.LinkGap + 2 * Dims.SlatPitch")
    pad = body.newObject("PartDesign::Pad", "TailClipPad")
    pad.Profile = sk
    pad.setExpression("Length", "Dims.ClipH")
    body.setExpression(".Placement.Base.x", "Dims.CenterX - Dims.ClipW / 2")
    body.setExpression(".Placement.Base.y", "Dims.DrawerInset + Dims.FrontT - Dims.DrawerOpen + Dims.DrawerInnerD + Dims.DrawerWall")
    body.setExpression(".Placement.Base.z", "Dims.LinkZ + Dims.CanvasT")
    grp = [o for o in doc.Objects if o.TypeId == "App::DocumentObjectGroup" and obj("DrawerBack") in o.Group]
    if grp:
        grp[0].addObject(body)
    try:
        body.ViewObject.ShapeColor = (0.55, 0.55, 0.6)
    except Exception:
        pass

doc.recompute()
bad = [o.Name for o in doc.Objects if not o.isValid()]
for s in ("TambourPath", "SideLeftGrooveSketch", "SideRightGrooveSketch", "TailClipSketch"):
    k = obj(s)
    print(s, "DoF", k.DoF, "full", k.FullyConstrained, "red", k.RedundantConstraints, "conf", k.ConflictingConstraints)
print("invalid:", bad)
for n in ("Width", "Depth", "Height", "BackY", "BackTopZ", "TopZ", "DrawerD", "DoorMaxTravel", "SlatCount",
          "DoorLength", "TrackLength", "TrackSpare", "TailS", "LinkY0", "LinkZ", "SlatLen", "PathBackY"):
    print(n, getattr(dims, n))
doc.save()
print("saved")

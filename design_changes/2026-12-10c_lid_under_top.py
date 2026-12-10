# 2026-12-10 (Max), branch lid-under-top, from tag `small`: +4in wide, +1in high; no drawer link and
# no bends at the back. The groove runs up the front, over the top radius and straight back under
# the Top. The depth is derived so the straight run holds the open lid, whose length equals the
# part visible when closed. The open lid stops with its handle HandleProud short of the Top.
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\design_changes\2026-12-10c_lid_under_top.py').read())"
import math
import FreeCAD as App
import Part
import Sketcher
from FreeCAD import Vector as V

doc = App.openDocument(r"D:\projects\breadbox\BreadBox_param_v2.FCStd")
dims = doc.getObjectsByLabel("Dims")[0]
obj = lambda l: doc.getObjectsByLabel(l)[0]


def add(name, typ, group, value=None, expr=None, doc_=""):
    if name not in dims.PropertiesList:
        dims.addProperty(typ, name, group, doc_)
    if value is not None:
        setattr(dims, name, value)
    if expr is not None:
        dims.setExpression(name, expr)


def g(e):
    q = dims.evalExpression(e)
    return float(getattr(q, "Value", q))


dims.Width = 354.0 + 101.6
dims.Height = 301.0 + 25.4
add("HandleProud", "App::PropertyLength", "RollTop", 25.0, doc_="Open lid: handle stops this far (path) short of the Top front edge")
add("TrackEndClear", "App::PropertyLength", "Tambour", expr="ToolDia / 2 + 1 mm", doc_="Open lid's last slat to the groove end")
add("PathEndY", "App::PropertyDistance", "Tambour",
    expr="DropY + DoorLength + DoorMaxTravel + TrackEndClear - PathRun - PathArc - DropArc",
    doc_="Back end of the tambour path / groove under the Top")
dims.setExpression("DoorMaxTravel", "HandleStopS - SlatStart - HandleProud")
dims.setExpression("Depth", "PathEndY + SlatBackClear + Wall")
dims.setExpression("TrackLength", "PathRun + PathArc + DropArc + PathEndY - DropY")
doc.recompute()


def chain(off, floor):
    """off > 0 moves toward the bend centres. 0 front line, 1 top arc, 2 drop arc, 3 run under the Top."""
    cy, cz = g("TopRadius"), g("ArcZ")
    da = math.asin((g("TrackTopZ") - cz - g("PathDropR")) / (g("PathR") - g("PathDropR")))
    R1, R2 = g("PathR") - off, g("PathDropR") - off
    dy, dz, end = g("DropY"), g("DropZ"), g("PathEndY")
    return [Part.LineSegment(V(cy - R1, floor, 0), V(cy - R1, cz, 0)),
            Part.ArcOfCircle(Part.Circle(V(cy, cz, 0), V(0, 0, 1), R1), math.pi - da, math.pi),
            Part.ArcOfCircle(Part.Circle(V(dy, dz, 0), V(0, 0, 1), R2), math.pi / 2, math.pi - da),
            Part.LineSegment(V(dy, dz + R2, 0), V(end, dz + R2, 0))]


def chain_cons(b):
    return [Sketcher.Constraint("Tangent", b, 2, b + 1, 2), Sketcher.Constraint("Tangent", b + 1, 1, b + 2, 2),
            Sketcher.Constraint("Tangent", b + 2, 1, b + 3, 1),
            Sketcher.Constraint("Vertical", b), Sketcher.Constraint("Horizontal", b + 3)]


def named(sk, c, name, expr):
    i = sk.addConstraint(c)
    sk.renameConstraint(i, name)
    sk.setExpression(".Constraints." + name, expr)


def reset(sk):
    for p, _ in list(sk.ExpressionEngine):
        if p.startswith(".Constraints."):
            sk.setExpression(p, None)
    sk.deleteAllGeometry()


tp = obj("TambourPath")
reset(tp)
tp.addGeometry(chain(0.0, g("UpperFloorZ")), False)
tp.addConstraint(chain_cons(0))
named(tp, Sketcher.Constraint("DistanceY", -1, 1, 0, 1, g("UpperFloorZ")), "FloorZ", "Dims.UpperFloorZ")
named(tp, Sketcher.Constraint("DistanceX", -1, 1, 1, 3, g("TopRadius")), "CenterY", "Dims.TopRadius")
named(tp, Sketcher.Constraint("DistanceY", -1, 1, 1, 3, g("ArcZ")), "CenterZ", "Dims.ArcZ")
named(tp, Sketcher.Constraint("Radius", 1, g("PathR")), "Radius", "Dims.PathR")
named(tp, Sketcher.Constraint("Radius", 2, g("PathDropR")), "DropRadius", "Dims.PathDropR")
named(tp, Sketcher.Constraint("DistanceY", -1, 1, 3, 1, g("TrackTopZ")), "TrackTopZ", "Dims.TrackTopZ")
named(tp, Sketcher.Constraint("DistanceX", -1, 1, 3, 2, g("PathEndY")), "PathEndY", "Dims.PathEndY")


def groove(sk):
    reset(sk)
    fl = g("UpperFloorZ - ToolDia / 2")
    inner = chain(g("GrooveWidth") / 2 - g("SlatInset"), fl)        # 0.26 toward the centres
    outer = chain(-(g("SlatInset") + g("GrooveWidth") / 2), fl)     # 8.14 away
    sk.addGeometry(inner, False)                                    # 0..3
    sk.addGeometry(outer, False)                                    # 4..7
    sk.addGeometry(Part.LineSegment(outer[0].StartPoint, inner[0].StartPoint), False)   # 8
    sk.addGeometry(Part.LineSegment(inner[3].EndPoint, outer[3].EndPoint), False)       # 9
    c = chain_cons(0) + chain_cons(4)
    c += [Sketcher.Constraint("Coincident", 8, 2, 0, 1), Sketcher.Constraint("Coincident", 8, 1, 4, 1),
          Sketcher.Constraint("Coincident", 9, 1, 3, 2), Sketcher.Constraint("Coincident", 9, 2, 7, 2),
          Sketcher.Constraint("Horizontal", 8), Sketcher.Constraint("Vertical", 9),
          Sketcher.Constraint("Coincident", 1, 3, 5, 3), Sketcher.Constraint("Coincident", 2, 3, 6, 3)]
    sk.addConstraint(c)
    named(sk, Sketcher.Constraint("DistanceY", -1, 1, 0, 1, fl), "FloorZ", "Dims.UpperFloorZ - Dims.ToolDia / 2")
    named(sk, Sketcher.Constraint("DistanceX", -1, 1, 1, 3, g("TopRadius")), "CenterY", "Dims.TopRadius")
    named(sk, Sketcher.Constraint("DistanceY", -1, 1, 1, 3, g("ArcZ")), "CenterZ", "Dims.ArcZ")
    named(sk, Sketcher.Constraint("Radius", 1, inner[1].Radius), "RInner", "Dims.GrooveRInner")
    named(sk, Sketcher.Constraint("Radius", 5, outer[1].Radius), "ROuter", "Dims.GrooveROuter")
    named(sk, Sketcher.Constraint("Radius", 2, inner[2].Radius), "DropRInner", "Dims.DropRInner")
    named(sk, Sketcher.Constraint("DistanceY", -1, 1, 3, 1, inner[3].StartPoint.y), "TopRunZ",
          "Dims.TopZ - Dims.TopClear - Dims.TrackInset - Dims.GrooveWidth / 2")
    named(sk, Sketcher.Constraint("DistanceX", -1, 1, 3, 2, g("PathEndY")), "EndY", "Dims.PathEndY")


for s in ("SideLeftGrooveSketch", "SideRightGrooveSketch"):
    groove(obj(s))
doc.recompute()

# dims of the old back bend and drop, now unused
for n in ("BackRun", "BendArc", "TopRun", "BendY", "BendZ", "PathBackY", "BendRInner", "PathBendR",
          "BackBendRadius", "BackEndZ"):
    if n in dims.PropertiesList:
        try:
            dims.setExpression(n, None)
            dims.removeProperty(n)
        except Exception as e:
            print("keep", n, e)
doc.recompute()

for s in ("TambourPath", "SideLeftGrooveSketch", "SideRightGrooveSketch"):
    k = obj(s)
    print(s, "DoF", k.DoF, "full", k.FullyConstrained, "red", k.RedundantConstraints, "conf", k.ConflictingConstraints)
print("invalid:", [o.Name for o in doc.Objects if not o.isValid()])
for n in ("Width", "Depth", "Height", "InnerD", "PathEndY", "DoorLength", "DoorTravel", "DoorMaxTravel", "SlatCount",
          "TrackLength", "TrackSpare", "OpeningCovered", "DrawerD", "SlatLen"):
    print(n, getattr(dims, n))
doc.save()
print("saved")

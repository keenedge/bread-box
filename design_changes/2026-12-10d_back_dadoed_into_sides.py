# 2026-12-10 (Max): "the back edge of the sides and the side edges of the back should be dadoed to each
# other: extend the back 6 mm on each end to reach into the dadoed sides".
# Each side gets a rabbet along its back edge, Wall (12) wide x BackDadoDepth (6) deep, running the full
# height (it runs out at the top into the top rabbet and out at the bottom). The Back grows 6 mm at each
# end (InnerW + 2 x BackDadoDepth) and moves 6 mm left; its shelf dado still runs through end to end.
# The box gets 6 mm narrower (Width 381.5) so Back + Top still fit end to end on Max's P1b panel.
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\design_changes\2026-12-10d_back_dadoed_into_sides.py').read())"
import FreeCAD as App
import Sketcher
from FreeCAD import Vector as V

doc = App.openDocument(r"D:\projects\breadbox\BreadBox_param_v2.FCStd")
dims = doc.getObject("Dims")
if "BackDadoDepth" not in dims.PropertiesList:
    dims.addProperty("App::PropertyLength", "BackDadoDepth", "Joints", "Back ends sit this deep in rabbets along the sides' back edges")
dims.setExpression("BackDadoDepth", "ShelfDadoDepth")
dims.Width = 381.5

back = doc.getObject("Back")
back.setExpression(".Placement.Base.x", "Dims.Wall - Dims.BackDadoDepth")
doc.getObject("BackSketch").setExpression(".Constraints.SizeW", "Dims.InnerW + 2 * Dims.BackDadoDepth")
doc.getObject("BackDadoSketch").setExpression(".Constraints.SizeW", "Dims.InnerW + 2 * Dims.BackDadoDepth")


def rect(sk):
    p = [V(0, 0, 0), V(10, 0, 0), V(10, 10, 0), V(0, 10, 0)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]), False)
    for i in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
    sk.addConstraint(Sketcher.Constraint("Horizontal", 0))
    sk.addConstraint(Sketcher.Constraint("Horizontal", 2))
    sk.addConstraint(Sketcher.Constraint("Vertical", 1))
    sk.addConstraint(Sketcher.Constraint("Vertical", 3))
    for nm, c in (("SizeW", Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 10)),
                  ("SizeH", Sketcher.Constraint("DistanceY", 1, 1, 1, 2, 10)),
                  ("PosX", Sketcher.Constraint("DistanceX", -1, 1, 0, 1, 10)),
                  ("PosY", Sketcher.Constraint("DistanceY", 0, 1, -1, 1, 10))):
        i = sk.addConstraint(c)
        sk.renameConstraint(i, nm)


import Part
for side in ("SideLeft", "SideRight"):
    body = doc.getObject(side)
    name = side + "BackRabbet"
    if doc.getObject(name):
        continue
    ref = doc.getObject(side + "DadoSketch")
    sk = body.newObject("Sketcher::SketchObject", name + "Sketch")
    sk.AttachmentSupport = ref.AttachmentSupport
    sk.MapMode = ref.MapMode
    sk.AttachmentOffset = ref.AttachmentOffset
    if ".AttachmentOffset.Base.z" in dict(ref.ExpressionEngine):
        sk.setExpression(".AttachmentOffset.Base.z", dict(ref.ExpressionEngine)[".AttachmentOffset.Base.z"])
    rect(sk)
    sk.setExpression(".Constraints.PosX", "Dims.Depth - Dims.Wall")
    sk.setExpression(".Constraints.SizeW", "Dims.Wall + Dims.DadoRunout")
    sk.setExpression(".Constraints.PosY", "Dims.DadoRunout")         # starts below the bottom edge
    sk.setExpression(".Constraints.SizeH", "Dims.Height + 2 * Dims.DadoRunout")
    pk = body.newObject("PartDesign::Pocket", name)
    pk.Profile = sk
    pk.Type = "Length"
    pk.setExpression("Length", "Dims.BackDadoDepth")
    pk.Reversed = doc.getObject(side + "Dado").Reversed
    pk.Refine = doc.getObject(side + "Dado").Refine
    sk.Visibility = False
doc.recompute()
doc.recompute()
print("RES bad", [o.Name for o in doc.Objects if not o.isValid()])
for n in ("SideLeftBackRabbetSketch", "SideRightBackRabbetSketch"):
    s = doc.getObject(n)
    print("RES", n, "dof", s.solve(), s.Shape.BoundBox)
for b in ("SideLeft", "SideRight", "Back"):
    print("RES", b, doc.getObject(b).Shape.BoundBox, doc.getObject(b).Shape.Volume)
doc.save()

# ---------------------------------------------------------------------------------------------
# Part 2 (Max, 19:10): "the pattern to copy is how the top fits with the sides". Like the Top's lip:
# the Back's ends are rabbeted on the INSIDE face, leaving a BackTongueT (6.6) tongue on the outside
# face that reaches BackDadoDepth (6) into a 6.6 wide x 6 deep rabbet along each side's back edge.
# The Back's shelf dado still runs through end to end (it notches the tongues where the shelf ends sit).
for n, expr, doc_ in (("BackTongueT", "TopTongueT", "Back end tongue thickness (outside face)"),
                      ("BackRabbetW", "BackTongueT + TopDadoClear", "Rabbet along each side's back edge (width)")):
    if n not in dims.PropertiesList:
        dims.addProperty("App::PropertyLength", n, "Joints", doc_)
    dims.setExpression(n, expr)
for side in ("SideLeft", "SideRight"):
    sk = doc.getObject(side + "BackRabbetSketch")
    sk.setExpression(".Constraints.PosX", "Dims.Depth - Dims.BackRabbetW")
    sk.setExpression(".Constraints.SizeW", "Dims.BackRabbetW + Dims.DadoRunout")

bbody = doc.getObject("Back")
if not doc.getObject("BackEndRabbet"):
    ref = doc.getObject("BackDadoSketch")
    sk = bbody.newObject("Sketcher::SketchObject", "BackEndRabbetSketch")
    sk.AttachmentSupport = ref.AttachmentSupport
    sk.MapMode = ref.MapMode
    sk.AttachmentOffset = ref.AttachmentOffset
    for k, v in dict(ref.ExpressionEngine).items():
        if k.startswith(".AttachmentOffset"):
            sk.setExpression(k, v)
    rect(sk)
    # second rectangle: copy the first four lines and constraints, geometry 4..7
    p = [V(20, 0, 0), V(30, 0, 0), V(30, 10, 0), V(20, 10, 0)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]), False)
    for i in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", 4 + i, 2, 4 + (i + 1) % 4, 1))
    sk.addConstraint(Sketcher.Constraint("Horizontal", 4))
    sk.addConstraint(Sketcher.Constraint("Horizontal", 6))
    sk.addConstraint(Sketcher.Constraint("Vertical", 5))
    sk.addConstraint(Sketcher.Constraint("Vertical", 7))
    for nm, c in (("SizeW2", Sketcher.Constraint("DistanceX", 4, 1, 4, 2, 10)),
                  ("SizeH2", Sketcher.Constraint("DistanceY", 5, 1, 5, 2, 10)),
                  ("PosX2", Sketcher.Constraint("DistanceX", -1, 1, 4, 1, 10)),
                  ("PosY2", Sketcher.Constraint("DistanceY", 4, 1, -1, 1, 10))):
        i = sk.addConstraint(c)
        sk.renameConstraint(i, nm)
    # left end: from past the end (runout) to 6 in; right end: from (length - 6) to past the end
    sk.setExpression(".Constraints.PosX", "-Dims.DadoRunout")
    sk.setExpression(".Constraints.SizeW", "Dims.BackDadoDepth + Dims.DadoRunout")
    sk.setExpression(".Constraints.PosX2", "Dims.InnerW + Dims.BackDadoDepth")
    sk.setExpression(".Constraints.SizeW2", "Dims.BackDadoDepth + Dims.DadoRunout")
    for a in ("", "2"):
        sk.setExpression(".Constraints.PosY" + a, "Dims.DadoRunout")
        sk.setExpression(".Constraints.SizeH" + a, "Dims.Height + 2 * Dims.DadoRunout")
    pk = bbody.newObject("PartDesign::Pocket", "BackEndRabbet")
    pk.Profile = sk
    pk.Type = "Length"
    pk.setExpression("Length", "Dims.Wall - Dims.BackTongueT")
    pk.Reversed = doc.getObject("BackDado").Reversed
    pk.Refine = doc.getObject("BackDado").Refine
    sk.Visibility = False
doc.recompute()
doc.recompute()
print("RES2 bad", [o.Name for o in doc.Objects if not o.isValid()])
s = doc.getObject("BackEndRabbetSketch")
print("RES2 dof", s.solve(), s.Shape.BoundBox)
b = doc.getObject("Back")
print("RES2 Back", b.Shape.BoundBox, round(b.Shape.Volume, 1), "removed", round(doc.getObject("BackEndRabbet").BaseFeature.Shape.cut(b.Shape).Volume, 1),
      doc.getObject("BackEndRabbet").BaseFeature.Shape.cut(b.Shape).BoundBox)
for x in ("SideLeft", "SideRight"):
    f = doc.getObject(x + "BackRabbet")
    print("RES2", x, f.BaseFeature.Shape.cut(f.Shape).BoundBox)
doc.save()

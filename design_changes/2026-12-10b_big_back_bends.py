# 2026-12-10 (Max): both back bends at the same radius as the top front bend; lid stops with its
# front edge and handle proud of the Top. Run after 2026-12-10_lid_drawer_link.py.
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\design_changes\2026-12-10b_big_back_bends.py').read())"
import FreeCAD as App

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


# groove-centre radius of the top front bend = TopRadius - TrackInset
dims.setExpression("BackBendRadius", "TopRadius - TrackInset")
dims.setExpression("LowBendRadius", "TopRadius - TrackInset")

add("BendClear", "App::PropertyLength", "Tambour", 2.0, doc_="Back corners to the canvas face in the back bends")
# Back: stands on the shelf; its top rear corner stays BendClear inside the bend over it.
dims.setExpression("BackTopZ", "BendZ + sqrt((PathBendR - CanvasT - BendClear) ^ 2 - (Depth - BackInset - BendY) ^ 2)")
add("BackBottomZ", "App::PropertyDistance", "Box", expr="UpperFloorZ", doc_="Back stands on the shelf")

# lid stop: handle and front edge proud of the Top's front edge
add("HandleProud", "App::PropertyLength", "RollTop", 25.0, doc_="Handle stops this far short of the Top front edge (path length)")
dims.setExpression("DoorMaxTravel", "HandleStopS - SlatStart - HandleProud")
doc.recompute()

obj("BackSketch").setExpression(".AttachmentOffset.Base.z", "Dims.BackBottomZ")
obj("BackPad").setExpression("Length", "Dims.BackTopZ - Dims.BackBottomZ")
back = obj("Back")
for lab in ("BackDado", "BackDadoSketch"):
    o = doc.getObjectsByLabel(lab)
    if o:
        if lab == "BackDado":
            back.removeObject(o[0])
        doc.removeObject(o[0].Name)
back.Tip = obj("BackPad")
doc.recompute()

print("invalid:", [o.Name for o in doc.Objects if not o.isValid()])
for n in ("Depth", "BackTopZ", "BackBottomZ", "PathBendR", "PathLowR", "DoorMaxTravel", "OpeningCovered", "SlatCount",
          "TrackSpare", "DrawerD", "TopRun", "BackRun", "LinkY0"):
    print(n, getattr(dims, n))
doc.save()
print("saved")

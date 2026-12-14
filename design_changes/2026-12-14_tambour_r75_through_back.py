# 2026-12-14 (Max): "the slats are binding. increase the outside radius to R75. make the two slot sides
# follow that curve as before" ... "keep the depth 249. make the tambour slot over the top extend right
# through the back of the box (I'll deal with the back piece later)".
# - Sides: outside front-top corner R50 -> R75 (TopRadius). The groove walls stay concentric with it
#   (11 mm in: centreline R64, walls R59.8 / R68.2), as before.
# - The blend from that arc into the run under the Top opens from R24 to R40 (TopDropRadius), so the
#   tightest bend in the slot is R40 (walls R35.8 / R44.2) instead of R24.
# - Depth is no longer derived from the track: it is fixed at 249.175 (the glued-panel box).
# - The groove's straight run under the Top now runs out through the back edge of each side
#   (PathEndY = Depth + DadoRunout). The Back still blocks it: Max will rework the Back later.
# - The Top starts at Y = TopRadius, so it is 25 mm shorter front to back (follows TopRadius).
#   freecadcmd -c "exec(open(r'C:\projects\bread-box\design_changes\2026-12-14_tambour_r75_through_back.py').read())"
import os
import FreeCAD as App

for ROOT in (r"C:\projects\bread-box", r"D:\projects\breadbox", r"D:\projects\bread-box",
             os.environ.get("BREADBOX_ROOT", "")):
    if ROOT and os.path.exists(os.path.join(ROOT, "BreadBox_param_v2.FCStd")):
        break
doc = App.openDocument(os.path.join(ROOT, "BreadBox_param_v2.FCStd"))
d = doc.getObject("Dims")

depth = float(d.Depth.Value)          # 249.175, keep it
d.setExpression("Depth", None)
d.Depth = depth
d.TopRadius = 75.0
d.TopDropRadius = 40.0
d.setExpression("PathEndY", "Depth + DadoRunout")   # the run under the Top goes out the back
doc.recompute()
print("Depth %.3f  TopRadius %.1f  TopDropRadius %.1f  SlatCount %d  DoorTravel %.2f  DoorMaxTravel %.2f  DropAngle %.2f"
      % (d.Depth.Value, d.TopRadius.Value, d.TopDropRadius.Value, d.SlatCount, d.DoorTravel.Value,
         d.DoorMaxTravel.Value, d.DropAngle.Value))
doc.save()

# Slot board: a 3.75 x 10 x 15/16 in blank with one 12 mm slot across it, and a CAM job for it.
# Run in FreeCAD 1.1 (GUI console or freecadcmd):
#   exec(open(r"D:\projects\breadbox\slot_board\build_slot_board.py").read())
# Change sizes in the Dims spreadsheet of SlotBoard.FCStd and rerun to rebuild the CAM job.
#
# Conventions follow the bread box CAM (cam/build_cam_12mm.py):
#   X along the 10 in length, Y across the 3.75 in width. X0 Y0 = front-left corner of the blank.
#   Z0 = spoilboard top, so the blank top is at Z = thickness.
#   T2 = 1/4 in 2-flute flat endmill, 18000 rpm, 145 in/min feed, 35 in/min plunge and ramp.
#   Pocket roughing: offset pattern, climb, 40% stepover, 1/8 in step-down, 5 deg ramp entry,
#   0.3 mm left on the walls, then one full-depth climb finish pass.
#   Post: Masso G3, inches, one .nc per operation.
#
# Max, 2026-12-09: 3 in from the X0 end to the slot CENTERLINE; slot centered across the width (Y);
#   1/4 in deep pocket.

import os
import FreeCAD as App
import Part
import Path.Main.Job as PJ
import Path.Main.Stock as PStock
import Path.Op.PocketShape as PS
import Path.Op.Profile as PR
import Path.Dressup.Gui.RampEntry as Ramp
from FreeCAD import Placement, Vector as V

GUI = App.GuiUp
if GUI:
    import FreeCADGui as Gui

IN = 25.4
DIR = r"D:\projects\breadbox\slot_board"
DOC = "SlotBoard"
FILE = os.path.join(DIR, DOC + ".FCStd")
OUT_DIR = os.path.join(DIR, "per_op")

DIMS = [  # alias, value (mm), note
    ("Length", 10 * IN, "Blank length (X)"),
    ("Width", 3.75 * IN, "Blank width (Y)"),
    ("Thick", 15 / 16 * IN, "Blank thickness (Z)"),
    ("SlotWidth", 12.0, "Slot width (along X)"),
    ("SlotLength", 2 * IN, "Slot length (across the board, Y)"),
    ("SlotCenterX", 3 * IN, "X0 end to slot centerline"),
    ("SlotDepth", 0.25 * IN, "Slot depth from the top"),
]

T2 = dict(num=2, label="T2 1/4in flat", dia=6.35, feed=145 * IN, plunge=35 * IN, rpm=18000, flutes=2)
STEP_POCKET = 0.125 * IN
STEPOVER = 40
FINISH = 0.012 * IN
RAMP_ANGLE = 85.0
SAFE_ABOVE = 5.0


def get_doc():
    if DOC in App.listDocuments():
        return App.getDocument(DOC)
    if os.path.exists(FILE):
        return App.openDocument(FILE)
    os.makedirs(DIR, exist_ok=True)
    d = App.newDocument(DOC)
    d.saveAs(FILE)
    return d


def dims(doc):
    s = doc.getObject("Dims")
    if s is None:
        s = doc.addObject("Spreadsheet::Sheet", "Dims")
        s.set("A1", "Parameter"); s.set("B1", "Value"); s.set("C1", "Note")
        for i, (alias, val, note) in enumerate(DIMS, start=2):
            s.set("A%d" % i, alias)
            s.set("B%d" % i, "=%.4f mm" % val)
            s.setAlias("B%d" % i, alias)
            s.set("C%d" % i, note)
        doc.recompute()
    return s


def model(doc):
    """Board = Blank box cut by the slot box, both driven by Dims."""
    if doc.getObject("Board"):
        return doc.getObject("Board")
    blank = doc.addObject("Part::Box", "Blank")
    for p, e in (("Length", "Dims.Length"), ("Width", "Dims.Width"), ("Height", "Dims.Thick")):
        blank.setExpression(p, e)
    slot = doc.addObject("Part::Box", "Slot")
    slot.setExpression("Length", "Dims.SlotWidth")
    slot.setExpression("Width", "Dims.SlotLength")
    slot.setExpression("Height", "Dims.SlotDepth + 1 mm")
    slot.setExpression(".Placement.Base.x", "Dims.SlotCenterX - Dims.SlotWidth / 2")
    slot.setExpression(".Placement.Base.y", "(Dims.Width - Dims.SlotLength) / 2")
    slot.setExpression(".Placement.Base.z", "Dims.Thick - Dims.SlotDepth")
    cut = doc.addObject("Part::Cut", "Board")
    cut.Base, cut.Tool = blank, slot
    doc.recompute()
    if GUI:
        blank.ViewObject.Visibility = slot.ViewObject.Visibility = False
    return cut


def remove_job(doc):
    for j in [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path")]:
        names = []

        def walk(o):
            if o is None or o.Name in names:
                return
            names.append(o.Name)
            for c in list(getattr(o, "Group", []) or []):
                walk(c)
            for a in ("Stock", "SetupSheet", "Operations", "Tools", "Model"):
                walk(getattr(o, a, None))
            for a in ("Base", "Tool"):
                c = getattr(o, a, None)
                if hasattr(c, "Name") and c.TypeId.startswith(("Path", "Part::FeaturePython")):
                    walk(c)
        walk(j)
        for n in names:
            o = doc.getObject(n)
            if o is not None:
                o.Label = "zzdel_" + n
        for n in reversed(names):
            if doc.getObject(n):
                doc.removeObject(n)
    for b in [o for o in doc.Objects if o.TypeId == "PartDesign::Body" and not o.InList]:
        b.removeObjectsFromDocument()
        doc.removeObject(b.Name)
    doc.recompute()


def controller(job):
    if job.Tools.Group:
        tc = job.Tools.Group[0]
        for extra in job.Tools.Group[1:]:
            job.Proxy.removeToolController(extra)
    else:
        from Path.Tool.toolbit import ToolBit
        import Path.Tool.Controller as TCm
        tool = ToolBit.from_shape_id("endmill", T2["label"]).attach_to_doc(job.Document)
        tc = TCm.Create("TC", tool=tool, toolNumber=T2["num"])
        job.Proxy.addToolController(tc)
    tc.Label = "%s %s" % (T2["label"], job.Label)
    tc.ToolNumber = T2["num"]
    tc.Tool.Diameter = T2["dia"]
    for p, v in (("Flutes", T2["flutes"]), ("CuttingEdgeHeight", 25.0), ("ShankDiameter", T2["dia"])):
        if hasattr(tc.Tool, p):
            setattr(tc.Tool, p, v)
    tc.HorizFeed = "%g mm/min" % T2["feed"]
    tc.VertFeed = "%g mm/min" % T2["plunge"]
    tc.HorizRapid = "5000 mm/min"
    tc.VertRapid = "2000 mm/min"
    tc.SpindleSpeed = T2["rpm"]
    tc.SpindleDir = "Forward"
    return tc


def set_depths(op, start, final, step):
    for p in ("StartDepth", "FinalDepth", "StepDown"):
        op.setExpression(p, None)
    op.StartDepth, op.FinalDepth, op.StepDown = start, final, step


def floor_face(shape, z):
    best = None
    for i, f in enumerate(shape.Faces):
        bb = f.BoundBox
        if bb.ZLength < 1e-6 and abs(bb.ZMin - z) < 1e-4:
            if best is None or f.Area > shape.Faces[best].Area:
                best = i
    return "Face%d" % (best + 1)


def edit_panel(op, gui_mod):
    if GUI:
        import Path.Op.Gui.Base as OpGui
        vp = OpGui.ViewProvider(op.ViewObject, gui_mod.Command.res)
        op.ViewObject.Proxy = vp
        vp.setDeleteObjectsOnReject(False)


def build():
    doc = get_doc()
    if GUI:
        App.setActiveDocument(doc.Name)
        Gui.ActiveDocument = Gui.getDocument(doc.Name)
    s = dims(doc)
    board = model(doc)
    remove_job(doc)
    L, W, T = s.Length.Value, s.Width.Value, s.Thick.Value
    zf = T - s.SlotDepth.Value

    job = PJ.Create("Job", [board])
    job.Label = "J_SlotBoard"
    if GUI:
        import Path.Main.Gui.Job as JobGui
        job.ViewObject.Proxy = JobGui.ViewProvider(job.ViewObject)
    clone = job.Model.Group[0]
    old = job.Stock
    job.Stock = PStock.CreateBox(job, V(L, W, T), Placement())
    if old:
        doc.removeObject(old.Name)
    tc = controller(job)
    doc.recompute()
    face = floor_face(clone.Shape, zf)

    PocketGui = ProfileGui = None
    if GUI:
        import Path.Op.Gui.PocketShape as PocketGui
        import Path.Op.Gui.Profile as ProfileGui
    op = PS.Create("Pocket", parentJob=job)
    op.Label = "01_T2_Pocket_Slot_base"
    op.Base = [(clone, [face])]
    op.ToolController = tc
    n = max(1, int(-(-(T - zf) // STEP_POCKET)))
    set_depths(op, T, zf, (T - zf) / n)
    for p in ("ClearingPattern", "OffsetPattern"):
        if hasattr(op, p):
            setattr(op, p, "Offset")
    op.StepOver = STEPOVER
    op.CutMode = "Climb"
    op.ExtraOffset = FINISH
    op.UseOutline = False
    edit_panel(op, PocketGui)
    doc.recompute()

    ramp = doc.addObject("Path::FeaturePython", "RampEntryDressup")
    dbo = Ramp.ObjectDressup(ramp)
    ramp.Base = op
    job.Proxy.addOperation(ramp, op)
    if GUI:
        ramp.ViewObject.Proxy = Ramp.ViewProviderDressup(ramp.ViewObject)
        op.ViewObject.Visibility = False
    dbo.setup(ramp)
    ramp.Angle = RAMP_ANGLE
    ramp.Method = "RampMethod1"
    ramp.RampFeedRate = "Vertical Feed Rate"
    ramp.Label = "01_T2_Pocket_Slot"
    job.Operations.Group = [o for o in job.Operations.Group if o.Name != op.Name]

    fin = PR.Create("Profile", parentJob=job)
    fin.Label = "02_T2_Pocket_Slot_Finish"
    fin.Base = [(clone, [face])]
    fin.ToolController = tc
    fin.Side = "Inside"
    fin.Direction = "CCW"     # climb on an inside wall with M3
    fin.processHoles = False
    fin.processPerimeter = True
    set_depths(fin, T, zf, T - zf)
    fin.OffsetExtra = 0.0
    edit_panel(fin, ProfileGui)

    safe = (T + SAFE_ABOVE) / IN
    pre = "G17 G54 G40 G80 G90 G94 G20\\nG0 Z%.4f" % safe
    post = "G0 Z%.4f\\nM05\\nG17 G54 G90 G80 G40\\nM30" % safe
    job.PostProcessor = "refactored_masso_g3"
    job.PostProcessorArgs = ('--no-show-editor --no-tlo --inches --precision=4 --preamble="%s" --postamble="%s"'
                             % (pre, post))
    job.OrderOutputBy = "Operation"
    job.SplitOutput = True
    os.makedirs(OUT_DIR, exist_ok=True)
    job.PostProcessorOutputFile = os.path.join(OUT_DIR, "%j.nc")
    doc.recompute()
    doc.save()
    bad = [o.Label for o in job.Operations.Group if not o.Path.Commands]
    print("SlotBoard: saved %s; ops %s; empty paths %s" % (FILE, [o.Label for o in job.Operations.Group], bad))
    return job


job = build()

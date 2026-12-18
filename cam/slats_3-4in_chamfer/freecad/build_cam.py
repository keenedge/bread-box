"""CAM job for the slat panel (run in FreeCAD after build_model.py, document SlatPanel_3_4in_Chamfer).

Op 1  T6 90deg V-bit, Engrave on the six gap centrelines, tip to Z 1.825 (5.175mm deep) in 4 steps.
      Running on the centreline is what chamfers BOTH slot edges: the V is 10.35mm wide at the top,
      the 1/4in slot is 6.35mm, so 2mm of 45deg chamfer is left on each side.
Op 2  T5 1/4in compression, Engrave on the same centrelines, through to Z -0.2 in 3 steps.
Posts one file per tool with the MASSO G3 post, inch output.
"""
import os
import FreeCAD as App
import Path.Main.Job as PJ
import Path.Op.Engrave as Engrave
import Path.Tool.Controller as PC
from Path.Tool.toolbit import ToolBit
import PathScripts.PathUtils as PathUtils

IN = 25.4
DOC = "SlatPanel_3_4in_Chamfer"
OUT = os.path.dirname(os.path.abspath(__file__))
STOCK_Z = 7.0
SAFE, CLEAR = 13.0, 9.0


def tool_controller(name, number, bit, hfeed_ipm, vfeed_ipm, rpm=18000):
    tc = PC.Create(name, tool=bit.attach_to_doc(App.ActiveDocument), toolNumber=number)
    tc.HorizFeed = f"{hfeed_ipm * IN} mm/min"
    tc.VertFeed = f"{vfeed_ipm * IN} mm/min"
    tc.HorizRapid = "5000 mm/min"
    tc.VertRapid = "2000 mm/min"
    tc.SpindleSpeed = rpm
    tc.SpindleDir = "Forward"
    return tc


def engrave(job, name, tc, lines, final, step):
    # With two controllers in the job, op creation asks the user to pick one (a GUI dialog, or an
    # UnboundLocalError headless). Hand it the controller we want instead.
    orig = PathUtils.findToolController
    PathUtils.findToolController = lambda *a, **k: tc
    try:
        op = Engrave.Create(name, parentJob=job)
    finally:
        PathUtils.findToolController = orig
    op.ToolController = tc
    op.BaseShapes = lines
    for p in ("StartDepth", "FinalDepth", "StepDown", "SafeHeight", "ClearanceHeight"):
        op.setExpression(p, None)
    op.StartDepth = STOCK_Z
    op.FinalDepth = final
    op.StepDown = step
    op.SafeHeight = CLEAR
    op.ClearanceHeight = SAFE
    return op


def build():
    doc = App.getDocument(DOC)
    App.setActiveDocument(DOC)
    if doc.getObject("Job"):
        raise RuntimeError("Job already exists: rebuild the model first (build_model.py makes a fresh document)")

    job = PJ.Create("Job", [doc.SlatPanel])
    job.Label = "Job_SlatPanel"
    # Stock = the blank exactly (no extra extents). Z0 = spoilboard, X0 Y0 = blank lower-left.
    st = job.Stock
    for p in ("ExtXneg", "ExtXpos", "ExtYneg", "ExtYpos", "ExtZneg", "ExtZpos"):
        setattr(st, p, 0)
    job.PostProcessor = "refactored_masso_g3"
    job.PostProcessorArgs = "--inches --no-show-editor"
    job.PostProcessorOutputFile = os.path.join(OUT, "%T.nc")
    job.OrderOutputBy = "Tool"
    job.SplitOutput = True

    # Drop the default controller the job creates; add ours.
    for tc in list(job.Tools.Group):
        g = job.Tools.Group
        g.remove(tc)
        job.Tools.Group = g
        doc.removeObject(tc.Name)

    vbit = ToolBit.from_dict({"name": "T6 90deg V-bit", "shape": "v-bit.fcstd", "parameter": {
        "Diameter": "12.7 mm", "CuttingEdgeAngle": "90 deg", "TipDiameter": "0 mm",
        "CuttingEdgeHeight": "6.35 mm", "Length": "50 mm", "ShankDiameter": "6.35 mm", "Flutes": 2}})
    comp = ToolBit.from_dict({"name": "T5 1/4in compression", "shape": "endmill.fcstd", "parameter": {
        "Diameter": "6.35 mm", "CuttingEdgeHeight": "22 mm", "Length": "50 mm",
        "ShankDiameter": "6.35 mm", "Flutes": 2}})
    tc6 = tool_controller("TC_T6_VBit90", 6, vbit, 60.0, 20.0)
    tc5 = tool_controller("TC_T5_Compression", 5, comp, 78.7, 35.0)
    job.Proxy.addToolController(tc6)
    job.Proxy.addToolController(tc5)

    lines = [o for o in doc.getObject("GapCentrelines").Group]
    engrave(job, "Op1_VChamfer_T6", tc6, lines, STOCK_Z - 5.175, 1.3)
    engrave(job, "Op2_Split_T5", tc5, lines, -0.2, 2.4)
    doc.recompute()
    return job


if __name__ == "__main__" or True:
    j = build()
    for op in j.Operations.Group:
        print(op.Label, len(op.Path.Commands), "cmds")

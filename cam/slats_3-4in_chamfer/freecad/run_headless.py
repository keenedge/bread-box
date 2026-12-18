"""freecadcmd run_headless.py : builds the model + CAM job, saves the FCStd and posts one NC per tool.
D:\\sw\\portable\\FreeCAD_1.1.3-Windows-x86_64-py311\\bin\\freecadcmd.exe run_headless.py
"""
import os
import FreeCAD as App

B = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()


def run(p):
    g = {"__file__": p, "__name__": "__main__"}
    exec(open(p).read(), g)
    return g


run(os.path.join(B, "build_model.py"))
run(os.path.join(B, "build_cam.py"))
doc = App.ActiveDocument
job = doc.Job
print([(t.Label, t.ToolNumber, str(t.HorizFeed), str(t.VertFeed)) for t in job.Tools.Group])
print("stock", job.Stock.Shape.BoundBox)
for op in job.Operations.Group:
    print(op.Label, op.StartDepth, op.FinalDepth, op.StepDown, len(op.Path.Commands), "cmds")
doc.saveAs(os.path.join(B, "SlatPanel_3-4in_Chamfer.FCStd"))
print("saved FCStd")

# Post one file per tool (job.OrderOutputBy = Tool, SplitOutput) with the MASSO G3 post, inches.
from Path.Post.Processor import PostProcessorFactory

post = PostProcessorFactory.get_post_processor(job, job.PostProcessor)
sections = post.export()
names = {6: "1_of_2_T6_VBIT_freecad.nc", 5: "2_of_2_T5_COMPRESSION_freecad.nc"}
MSG = {6: "MSG T6 VBIT ZERO Z ON SPOILBOARD", 5: "MSG T5 COMPRESSION ZERO Z ON SPOILBOARD"}
for sec_name, gcode in sections:        # split by tool: section name is the tool number
    tn = int(sec_name)
    fn = os.path.join(B, names[tn])
    # Onefinity Elite (MASSO G3): match the hand-written files that run on it. No G43 tool-length
    # offset (Z is zeroed on the spoilboard for each tool), and a MSG prompt after the tool change.
    out = []
    for ln in gcode.splitlines():
        if ln.startswith("G43"):
            continue
        out.append(ln)
        if ln.startswith(f"T{tn} M6"):
            out.append(MSG[tn])
    gcode = "\n".join(out) + "\n"
    open(fn, "w", newline="\r\n").write(gcode)
    print("wrote", sec_name, "->", fn, len(gcode.splitlines()), "lines")

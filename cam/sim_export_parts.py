# Exports the reference for sim_nc.py: per CAM job, the blank size and each nested part as a binary
# STL in job coordinates (X0 Y0 = front-left of the blank, Z0 = spoilboard).
# Run headless (no GUI needed):
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\cam\sim_export_parts.py').read())"
# Writes cam\param_v2\sim\ref\<job>.json and <job>_<part>.stl.

import json
import os

import FreeCAD as App
import MeshPart

ROOT = os.environ.get("BREADBOX_ROOT", r"D:\projects\breadbox")
CAM_FILE = os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd")
OUT = os.path.join(ROOT, "cam", "param_v2", "sim", "ref")
JOBS = ["J12_BoxSides", "J12_BoxBackTop", "J12_Shelf", "J12_Drawer", "J12_SlicingBoard", "J6_DrawerBottom",
        "J7_SlatStrips", "J7_SlatMat"]


def export():
    os.makedirs(OUT, exist_ok=True)
    name = os.path.basename(CAM_FILE)[:-6]
    doc = App.getDocument(name) if name in App.listDocuments() else App.openDocument(CAM_FILE, True)
    for label in JOBS:
        job = [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path") and o.Label == label][0]
        bb = job.Stock.Shape.BoundBox
        parts = []
        for o in doc.Objects:
            if not o.Name.startswith(label + "_") or o.Name.endswith("_Parts"):
                continue
            rest = o.Name[len(label) + 1:]
            if "_" in rest or not hasattr(o, "Shape") or not o.Shape.Solids:
                continue
            m = MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=0.02, AngularDeflection=0.1)
            path = os.path.join(OUT, "%s_%s.stl" % (label, rest))
            m.write(path)
            pb = o.Shape.BoundBox
            parts.append(dict(name=rest, stl=os.path.basename(path), bbox=[pb.XMin, pb.YMin, pb.ZMin, pb.XMax, pb.YMax, pb.ZMax]))
        vlines = []
        vl = doc.getObject(label + "_VLines")
        if vl is not None:
            vlines = [[e.Vertexes[0].X, e.Vertexes[0].Y, e.Vertexes[-1].X, e.Vertexes[-1].Y] for e in vl.Shape.Edges]
        info = dict(job=label, blank=[bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax], parts=parts, vlines=vlines)
        with open(os.path.join(OUT, label + ".json"), "w") as f:
            json.dump(info, f, indent=1)
        print(label, len(parts), [round(v, 2) for v in info["blank"]])


export()

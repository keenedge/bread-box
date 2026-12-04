# Dumps the settings of every operation in BreadBox_CAM_12mm to cam_ops.json, for cam_passes.py.
# Run inside FreeCAD with the CAM document open (or let it open it):
#   import sys; sys.path.insert(0, r"D:\projects\breadbox\cam"); import cam_ops_dump; cam_ops_dump.run()

import json
import os

import FreeCAD as App

import tab_spacing as TabSpacing

HERE = os.path.dirname(os.path.abspath(__file__))
CAM_FILE = os.path.join(HERE, "param_v2", "BreadBox_CAM_12mm.FCStd")
ORDER = ["J12_BoxSides", "J12_BoxBackTop", "J12_Shelf", "J12_Drawer", "J12_SlicingBoard", "J6_DrawerBottom",
         "J7_SlatStrips", "J7_SlatMat"]


def _v(q):
    return None if q is None else float(getattr(q, "Value", q))


def op_row(op, top):
    ramp = None
    base = op
    while not hasattr(base, "FinalDepth") and hasattr(base, "Base"):
        if hasattr(base, "Angle") and hasattr(base, "RampFeedRate"):
            ramp = base
        base = base.Base
    tags = TabSpacing.tags_of(op)
    tc = base.ToolController
    custom = not hasattr(base, "FinalDepth")
    zs = [c.Parameters["Z"] for c in op.Path.Commands if "Z" in c.Parameters] if custom else []
    kind = "Custom" if custom else ("Pocket" if base.Name.startswith("Pocket") else "Profile")
    stock = 0.0
    if hasattr(base, "OffsetExtra"):
        stock = _v(base.OffsetExtra)
    elif hasattr(base, "ExtraOffset"):
        stock = abs(_v(base.ExtraOffset))
    return dict(
        label=op.Label, type=kind, finish=op.Label.endswith("_Finish"),
        start=top if custom else _v(base.StartDepth), final=min(zs) if custom else _v(base.FinalDepth),
        step=None if custom else _v(base.StepDown), stock=stock,
        stepover=getattr(base, "StepOver", None), cut=getattr(base, "CutMode", getattr(base, "Direction", "")),
        side=getattr(base, "Side", ""), feed=_v(tc.HorizFeed) * 60, plunge=_v(tc.VertFeed) * 60,
        rpm=float(tc.SpindleSpeed), dia=_v(tc.Tool.Diameter), tool=int(tc.ToolNumber),
        clearance=None if custom else _v(base.ClearanceHeight), safe=None if custom else _v(base.SafeHeight),
        ramp=ramp is not None, ramp_angle=None if ramp is None else round(90 - _v(ramp.Angle), 3),
        tab_h=None if tags is None else _v(tags.Height), tab_w=None if tags is None else _v(tags.Width),
        tabs=0 if tags is None else len(tags.Positions) - len(tags.Disabled))


def run():
    name = os.path.basename(CAM_FILE)[:-6]
    doc = App.getDocument(name) if name in App.listDocuments() else App.openDocument(CAM_FILE)
    out = {}
    for label in ORDER:
        job = [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path") and o.Label == label][0]
        out[label] = [op_row(op, job.Stock.Shape.BoundBox.ZMax) for op in job.Operations.Group]
    with open(os.path.join(HERE, "cam_ops.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return {k: len(v) for k, v in out.items()}

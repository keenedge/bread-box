# Posts every bread box CAM job to one .nc file per operation, in cam\param_v2\per_op.
# Run inside FreeCAD (GUI or console) with the jobs' documents open, or let it open them:
#   exec(open(r"D:\projects\breadbox\cam\post_per_op.py").read())
# or
#   import sys; sys.path.insert(0, r"D:\projects\breadbox\cam"); import post_per_op; post_per_op.run()
#
# Uses each job's own settings (set by build_cam_12mm.set_post):
#   PostProcessor refactored_masso_g3, OrderOutputBy Operation, SplitOutput true,
#   output file D:\projects\breadbox\cam\param_v2\per_op\%j.nc, inch output, own preamble and
#   postamble. FreeCAD names each file <job>-<operation label>-n.nc; the -n is dropped here,
#   so files are <job>-<NN_T2_...>.nc. Old files of a job are
#   deleted first so no stale operation file stays behind.

import glob
import os
import re

import FreeCAD as App
from Path.Post.Processor import PostProcessorFactory
from Path.Post.Utils import FilenameGenerator

ROOT = r"D:\projects\breadbox"
OUT_DIR = os.path.join(ROOT, "cam", "param_v2", "per_op")
JOBS = [("BreadBox_CAM_12mm", os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), "J12_BoxSides"),
        ("BreadBox_CAM_12mm", os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), "J12_BoxBackTop"),
        ("BreadBox_CAM_12mm", os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), "J12_Drawer"),
        ("BreadBox_CAM_12mm", os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), "J12_SlicingBoard"),
        ("BreadBox_CAM_12mm", os.path.join(ROOT, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd"), "J6_DrawerBottom")]


def _doc(name, path):
    if name in App.listDocuments():
        return App.getDocument(name)
    return App.openDocument(path)


def _job(doc, label):
    return [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path") and o.Label == label][0]


def post_job(job):
    os.makedirs(OUT_DIR, exist_ok=True)
    for old in glob.glob(os.path.join(OUT_DIR, job.Label + "-*.nc")):
        os.remove(old)
    App.setActiveDocument(job.Document.Name)    # the file header names the active document
    job.Document.recompute()
    pp = PostProcessorFactory.get_post_processor(job, job.PostProcessor)
    data = pp.export()
    if not data:
        raise RuntimeError("post failed for " + job.Label)
    gen = FilenameGenerator(job=job)
    names = gen.generate_filenames()
    written = []
    for subpart, gcode in data:
        gen.set_subpartname("" if subpart == "allitems" else subpart)
        fname = next(names)
        # FreeCAD adds -1, -2 ... after the 2nd file; the NN_ prefix already orders them
        fname = re.sub(r"-\d+\.nc$", ".nc", fname)
        if gcode is None:
            continue
        with open(fname, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(gcode)
        written.append(fname)
    return written


def run():
    out = {}
    for doc_name, path, label in JOBS:
        out[label] = post_job(_job(_doc(doc_name, path), label))
    return out


if __name__ == "__main__" or __name__ == "__builtin__" or "post_per_op" not in __name__:
    for k, v in run().items():
        print(k, len(v))
        for f in v:
            print("   ", os.path.basename(f))

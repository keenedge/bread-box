# Posts J_SlotBoard to one .nc per operation in slot_board\per_op (same approach as cam\post_per_op.py).
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\slot_board\post_slot_board.py').read())"
import glob, os, re
import FreeCAD as App
from Path.Post.Processor import PostProcessorFactory
from Path.Post.Utils import FilenameGenerator

FILE = r"D:\projects\breadbox\slot_board\SlotBoard.FCStd"
OUT_DIR = r"D:\projects\breadbox\slot_board\per_op"

doc = App.getDocument("SlotBoard") if "SlotBoard" in App.listDocuments() else App.openDocument(FILE)
job = [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path") and o.Label == "J_SlotBoard"][0]
os.makedirs(OUT_DIR, exist_ok=True)
for old in glob.glob(os.path.join(OUT_DIR, job.Label + "-*.nc")):
    os.remove(old)
App.setActiveDocument(doc.Name)
doc.recompute()
data = PostProcessorFactory.get_post_processor(job, job.PostProcessor).export()
if not data:
    raise RuntimeError("post failed")
gen = FilenameGenerator(job=job)
names = gen.generate_filenames()
for subpart, gcode in data:
    gen.set_subpartname("" if subpart == "allitems" else subpart)
    fname = re.sub(r"-\d+\.nc$", ".nc", next(names))
    if gcode is None:
        continue
    with open(fname, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(gcode)
    print("wrote", fname)

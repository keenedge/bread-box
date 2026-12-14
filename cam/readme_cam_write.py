# Writes README_CAM.txt from README_CAM.tmpl, the run order (readme_cam_runorder.py) and check_report.txt.
#   python readme_cam_write.py
import os, re, sys
sys.path.insert(0, os.path.join(os.environ.get("BREADBOX_ROOT", r"D:\projects\breadbox"), "cam"))
import readme_cam_runorder as R
d = os.path.join(os.environ.get("BREADBOX_ROOT", r"D:\projects\breadbox"), "cam")
t = open(os.path.join(d, "README_CAM.tmpl"), encoding="utf-8").read()
text, mins = R.block()
n = len([f for f in os.listdir(os.path.join(d, "param_v2", "per_op")) if f.endswith(".nc")])
panels = sum(v for k, v in mins.items() if not k.startswith("J7"))
rep = open(os.path.join(d, "param_v2", "per_op", "check_report.txt")).read()
bad = [ln.strip() for ln in rep.splitlines() if re.match(r"\s+\d\d_", ln) and not ln.rstrip().endswith("OK")]
notes = ("Result (2026-12-04): all %d files OK." % n) if not bad else (
    "Result: %d file(s) NOT OK:\n  " % len(bad) + "\n  ".join(bad))
b6 = 6 * mins["J7_SlatStrips"]
a1 = mins["J7_SlatMat"]
totals = ("TOTALS: box and drawer jobs about %d min. Slats: method B, J7_SlatStrips on 6 blanks, about %d min;\n"
          "  method A, J7_SlatMat, about %d min. Run only ONE slat job. Whole box about %d min (B) or %d min (A)."
          % (panels, b6, a1, panels + b6, panels + a1))
t = (t.replace("{NFILES}", str(n)).replace("{RUN_ORDER}", text).replace("{TOTALS}", totals)
     .replace("{CHECK_NOTES}", notes))
open(os.path.join(d, "README_CAM.txt"), "w", encoding="utf-8").write(t)
print(notes)
print(totals)

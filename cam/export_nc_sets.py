# Copies the posted per-operation .nc files into a named set folder and also joins them into one
# file per panel (job), in run order:
#   <set>\per_op\     one file per operation (same as cam\param_v2\per_op)
#   <set>\per_panel\  one file per panel, e.g. P1a_J12_BoxSides.nc
# In a per-panel file the M30 of every operation but the last is dropped, and a repeated tool call of
# the same tool is dropped (the spindle restarts with M3 at each operation). Where the tool changes
# (J7_SlatMat: T3 then T2) an M0 pause with a RE-ZERO Z note is put before the new tool: the files
# have no tool-length offset.
#   python cam\export_nc_sets.py <set name>
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "param_v2", "per_op")
PANEL = {"J12_BoxSides": "P1a", "J12_BoxBackTop": "P1b", "J12_Shelf": "P1c", "J12_Drawer": "P2a",
         "J12_SlicingBoard": "P2b", "J6_DrawerBottom": "P3", "J7_SlatStrips": "P4", "J7_SlatMat": "P5"}


def main(name):
    out = os.path.join(HERE, "param_v2", name)
    per_op, per_panel = os.path.join(out, "per_op"), os.path.join(out, "per_panel")
    for d in (per_op, per_panel):
        os.makedirs(d, exist_ok=True)
    files = sorted(f for f in os.listdir(SRC) if f.endswith(".nc"))
    for f in files + ["check_report.txt"]:
        if os.path.exists(os.path.join(SRC, f)):
            shutil.copy2(os.path.join(SRC, f), per_op)
    jobs = {}
    for f in files:
        jobs.setdefault(f.split("-")[0], []).append(f)
    for job, fs in jobs.items():
        fs.sort(key=lambda f: int(re.match(r".*?-(\d+)_", f).group(1)))
        lines, tool = ["(%s %s - all %d operations in run order, joined from per_op)" % (PANEL.get(job, ""), job, len(fs))], None
        for i, f in enumerate(fs):
            lines.append("(===== %s =====)" % f[:-3])
            for ln in open(os.path.join(SRC, f), encoding="utf-8").read().splitlines():
                s = ln.strip()
                m = re.match(r"^T(\d+) M6$", s)
                if m:
                    if m.group(1) == tool:
                        continue
                    if tool is not None:
                        lines.append("(TOOL CHANGE TO T%s: RE-ZERO Z ON THE SPOILBOARD, THEN CYCLE START)" % m.group(1))
                        lines.append("M0")
                    tool = m.group(1)
                if s == "M30" and i < len(fs) - 1:
                    continue
                lines.append(ln)
        with open(os.path.join(per_panel, "%s_%s.nc" % (PANEL.get(job, "X"), job)), "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print(out, len(files), "op files,", len(jobs), "panel files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "glued_panels")

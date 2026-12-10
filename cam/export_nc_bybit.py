# NC set for TWO 1/4 in flat bits (Max, 2026-12-10): a DOWNCUT (T2) and an UPCUT (T4), plus the 30 deg
# V-bit (T3) on the slat mat. Same toolpaths as cam\param_v2\per_op (one 1/4 in tool in the CAM);
# only the tool numbers and the run order change. Per panel:
#   1. every pocket (dados, rabbets, grooves, slots) roughing + finish   T2 downcut  (crisp top edges)
#   2. V-grooves (slat mat only)                                         T3 V-bit
#   3. every outside profile, roughing                                  T4 upcut    (clears chips from the deep cut)
#   4. every outside profile, finish (one full-depth 0.3 mm wall pass)  T2 downcut  (crisp top edge; the
#      bottom edge is backed by the spoilboard)
# Writes <set>\per_op (renumbered in this order, tool in the name) and <set>\per_panel (joined; an M0
# pause with a RE-ZERO Z note at every bit change: the files have no tool-length offset).
#   python cam\export_nc_bybit.py [set name]
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "param_v2", "per_op")
PANEL = {"J12_BoxSides": "P1a", "J12_BoxBackTop": "P1b", "J12_Shelf": "P1c", "J12_Drawer": "P2a",
         "J12_SlicingBoard": "P2b", "J6_DrawerBottom": "P3", "J7_SlatStrips": "P4", "J7_SlatMat": "P5"}
BIT = {"T2": "1/4in DOWNCUT", "T3": "30deg V-bit", "T4": "1/4in UPCUT"}


def stage(f):
    """(stage, tool) for a per_op file name like J12_Drawer-17_T2_Profile_DrawerFront_outline.nc"""
    kind = f.split("_")[3] if f.split("-")[0].count("_") == 1 else f.split("-", 1)[1].split("_")[2]
    fin = f.endswith("_Finish.nc")
    if "_T3_" in f:
        return 2, "T3"
    if "_Profile_" in f:
        return (4, "T2") if fin else (3, "T4")
    return 1, "T2"


def retool(text, tool):
    text = re.sub(r"^T2 M6$", "%s M6" % tool, text, flags=re.M)
    return text.replace("T2 1/4in flat", "%s %s" % (tool, BIT[tool]))


def main(name):
    out = os.path.join(HERE, "param_v2", name)
    per_op, per_panel = os.path.join(out, "per_op"), os.path.join(out, "per_panel")
    for d in (per_op, per_panel):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    files = sorted(f for f in os.listdir(SRC) if f.endswith(".nc"))
    jobs = {}
    for f in files:
        jobs.setdefault(f.split("-")[0], []).append(f)
    summary = []
    for job, fs in jobs.items():
        fs.sort(key=lambda f: (stage(f)[0], int(re.match(r".*?-(\d+)_", f).group(1))))
        lines = ["(%s %s - %d operations, ordered by bit: downcut pockets, upcut profile roughing, downcut profile finish)"
                 % (PANEL[job], job, len(fs))]
        tool = None
        for n, f in enumerate(fs, 1):
            st, t = stage(f)
            new = "%s-%02d_%s_%s" % (job, n, t, f.split("_", 3)[3] if f.count("_") >= 3 else f)
            new = re.sub(r"^(.*?-\d\d_T\d_)(?:\d\d_T\d_)?", r"\1", "%s-%02d_%s_%s" % (job, n, t, re.sub(r"^.*?-\d+_T\d_", "", f)))
            text = retool(open(os.path.join(SRC, f), encoding="utf-8").read(), t)
            with open(os.path.join(per_op, new), "w", encoding="utf-8", newline="\r\n") as fh:
                fh.write(text.replace("\r\n", "\n"))
            lines.append("(===== %s =====)" % new[:-3])
            for ln in text.splitlines():
                s = ln.strip()
                m = re.match(r"^T(\d+) M6$", s)
                if m:
                    if "T" + m.group(1) == tool:
                        continue
                    if tool is not None:
                        lines.append("(BIT CHANGE: LOAD T%s %s, RE-ZERO Z ON THE SPOILBOARD, THEN CYCLE START)" % (m.group(1), BIT["T" + m.group(1)]))
                        lines.append("M0")
                    tool = "T" + m.group(1)
                if s == "M30" and n < len(fs):
                    continue
                lines.append(ln)
            summary.append((job, new))
        with open(os.path.join(per_panel, "%s_%s.nc" % (PANEL[job], job)), "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write("\n".join(lines) + "\n")
    shutil.copy2(os.path.join(SRC, "check_report.txt"), per_op)
    with open(os.path.join(out, "RUN_ORDER.txt"), "w", encoding="utf-8") as fh:
        fh.write("Bits: T2 = 1/4in DOWNCUT, T4 = 1/4in UPCUT (same 6.35 mm diameter), T3 = 30deg V-bit (slat mat only).\n"
                 "Re-zero Z on the spoilboard after every bit change (no tool-length offset in the files).\n"
                 "The toolpaths are the checked ones in cam\\param_v2\\per_op; only the bit and the order differ.\n\n")
        cur = None
        for job, f in summary:
            if job != cur:
                fh.write("\n%s %s\n" % (PANEL[job], job))
                cur = job
            fh.write("  %s\n" % f)
    print(out, len(summary), "op files,", len(jobs), "panel files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "optimized_by_bit")

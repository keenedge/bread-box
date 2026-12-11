# NC set for TWO 1/4 in flat bits (Max, 2026-12-10): a DOWNCUT (T2) and an UPCUT (T4), plus the 30 deg
# V-bit (T3) on the slat mat. Same toolpaths as cam\param_v2\per_op (one 1/4 in tool in the CAM);
# only the tool numbers and the run order change. Per panel:
#   1. every pocket (dados, rabbets, grooves, slots) roughing + finish   T2 downcut  (crisp top edges)
#   2. V-grooves (slat mat only)                                         T3 V-bit
#   3. every outside profile, roughing                                  T4 upcut    (clears chips from the deep cut)
#   4. every outside profile, finish (the 0.3 mm wall pass), STOPPED 1 mm above the bottom
#                                                                        T2 downcut  (crisp top edge)
#   5. every outside profile, release: the same finish path at full depth (through the last 1 mm,
#      same tabs)                                                        T4 upcut    (crisp bottom edge)
#   (Max, 2026-12-10. The slat mat trim stops above the canvas, so it has no release pass.)
# Writes <set>\per_op (renumbered in this order, tool in the name) and <set>\per_panel (joined; an M0
# pause with a RE-ZERO Z note at every bit change: the files have no tool-length offset).
#   python cam\export_nc_bybit.py [set name]
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "param_v2", "per_op")
PANEL = {"J12_BoxSides": "P1a", "J12_BoxBackTop": "P1b", "J12_Shelf": "P1c", "J12_Drawer": "P2a",
         "J12_SlicingBoard": "P2b", "J6_DrawerBottom": "P3", "J7_SlatStrips": "P4", "J7_SlatMat": "P5"}
BIT = {"T2": "1/4in DOWNCUT", "T3": "30deg V-bit", "T4": "1/4in UPCUT"}
STOP_IN = 1.0 / 25.4        # the downcut finish stops this far above the spoilboard (Z0 = spoilboard)


def clamp_z(text, zmin):
    """Raise every Z word below zmin to zmin (all moves in these files carry an explicit Z)."""
    def f(m):
        z = float(m.group(1))
        return "Z%.4f" % zmin if z < zmin else m.group(0)
    return re.sub(r"Z(-?\d*\.?\d+)", f, text)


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


def spindle_once(lines):
    """Keep the spindle running through a joined file: drop every M5/M05, then stop it only before each
    M0 pause and the final M30, and drop an M3 when it is already running and a repeat call of the
    same tool."""
    out, on, tool = [], False, None
    for ln in lines:
        s = ln.strip()
        if re.match(r"^T\d+ M6$", s):
            if s == tool:
                continue          # same bit again: no tool change (the MASSO would stop for it)
            tool = s
        if s in ("M5", "M05"):
            continue
        if s in ("M0", "M30"):
            if on:
                out.append("M5")
                on = False
        elif s.startswith("M3 "):
            if on:
                continue
            on = True
        out.append(ln)
    return out


def main(name):
    out = os.path.join(HERE, "param_v2", name)
    per_op, per_panel = os.path.join(out, "per_op"), os.path.join(out, "per_panel")
    per_stage = os.path.join(out, "per_panel_by_bit")
    per_piece = os.path.join(out, "per_piece")
    for d in (per_op, per_panel, per_stage, per_piece):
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
        # release passes: the finish files again, at full depth, with the upcut (not on the slat mat)
        items = [(f, stage(f)[1], None) for f in fs]
        items = [(f, t, "stop" if stage(f)[0] == 4 and job != "J7_SlatMat" else None) for f, t, _ in items]
        items += [(f, "T4", "release") for f in fs if stage(f)[0] == 4 and job != "J7_SlatMat"]
        lines = ["(%s %s - ordered by bit: downcut pockets, upcut profile roughing, downcut profile finish to 1 mm above"
                 " the bottom, upcut release pass)" % (PANEL[job], job)]
        tool = None
        pieces = {}          # part -> [(new name, text), ...] in run order
        stages = []          # [(tool, [(new name, text), ...]), ...] consecutive ops on one bit
        for n, (f, t, mode) in enumerate(items, 1):
            base = re.sub(r"^.*?-\d+_T\d_", "", f)
            if mode == "stop":
                base = base.replace("_Finish.nc", "_Finish_Stop1mm.nc")
            elif mode == "release":
                base = base.replace("_Finish.nc", "_Release.nc")
            new = "%s-%02d_%s_%s" % (job, n, t, base)
            text = retool(open(os.path.join(SRC, f), encoding="utf-8").read(), t)
            if mode == "stop":
                text = clamp_z(text, STOP_IN)
            with open(os.path.join(per_op, new), "w", encoding="utf-8", newline="\r\n") as fh:
                fh.write(text.replace("\r\n", "\n"))
            if not stages or stages[-1][0] != t:
                stages.append((t, []))
            stages[-1][1].append((new, text))
            lines.append("(===== %s =====)" % new[:-3])
            for ln in text.splitlines():
                s = ln.strip()
                m = re.match(r"^T(\d+) M6$", s)
                if m:
                    if "T" + m.group(1) == tool:
                        continue
                    if tool is not None:
                        lines.append("(BIT CHANGE: LOAD T%s %s, RE-ZERO Z ON THE SPOILBOARD, THEN CYCLE START)" % (m.group(1), BIT["T" + m.group(1)]))
                        lines.append("MSG LOAD T%s %s ZERO Z" % (m.group(1), "UPCUT" if m.group(1) == "4" else
                                                                         "DOWNCUT" if m.group(1) == "2" else "VBIT"))
                        lines.append("M0")
                    tool = "T" + m.group(1)
                if s == "M30" and n < len(items):
                    continue
                lines.append(ln)
            summary.append((job, new))
            part = re.match(r"(?:Pocket|Profile|VGroove)_([A-Za-z0-9]+)", base).group(1)
            pieces.setdefault(part, []).append((new, text))
        with open(os.path.join(per_panel, "%s_%s.nc" % (PANEL[job], job)), "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write("\n".join(spindle_once(lines)) + "\n")
        # one file per part: every cut for that part, bit changes inside (MSG + M0 + T M6)
        for k, (part, ops) in enumerate(pieces.items(), 1):
            body = ["(%s %s - PART %s: all its cuts in run order. Start with the bit the first T line names, zero Z"
                    " on the SPOILBOARD. At each prompt: load the bit named, re-zero Z on the spoilboard, cycle start.)"
                    % (PANEL[job], job, part)]
            cur = None
            for j, (new, text) in enumerate(ops):
                body.append("(===== %s =====)" % new[:-3])
                for ln in text.splitlines():
                    st = ln.strip()
                    m = re.match(r"^T(\d+) M6$", st)
                    if m and cur is not None and "T" + m.group(1) != cur:
                        t = m.group(1)
                        body.append("(BIT CHANGE: LOAD T%s %s, RE-ZERO Z ON THE SPOILBOARD, THEN CYCLE START)" % (t, BIT["T" + t]))
                        body.append("MSG LOAD T%s %s ZERO Z" % (t, {"4": "UPCUT", "2": "DOWNCUT"}.get(t, "VBIT")))
                        body.append("M0")
                    if m:
                        cur = "T" + m.group(1)
                    if st == "M30" and j < len(ops) - 1:
                        continue
                    body.append(ln)
            with open(os.path.join(per_piece, "%s_%d_%s.nc" % (PANEL[job], k, part)), "w", encoding="utf-8", newline="\r\n") as fh:
                fh.write("\n".join(spindle_once(body)) + "\n")
        # one file per bit stage: no reliance on the controller pausing mid-file
        for k, (t, ops) in enumerate(stages, 1):
            body = ["(%s %s - STAGE %d OF %d: %s %s. Load %s, zero Z on the SPOILBOARD, run.)"
                    % (PANEL[job], job, k, len(stages), t, BIT[t], BIT[t])]
            for j, (new, text) in enumerate(ops):
                body.append("(===== %s =====)" % new[:-3])
                for ln in text.splitlines():
                    if ln.strip() == "M30" and j < len(ops) - 1:
                        continue
                    body.append(ln)
            fn = "%s_%d_of_%d_%s_%s.nc" % (PANEL[job], k, len(stages), t, BIT[t].split()[-1].replace("V-bit", "VBIT"))
            with open(os.path.join(per_stage, fn), "w", encoding="utf-8", newline="\r\n") as fh:
                fh.write("\n".join(spindle_once(body)) + "\n")
    shutil.copy2(os.path.join(SRC, "check_report.txt"), per_op)
    with open(os.path.join(out, "RUN_ORDER.txt"), "w", encoding="utf-8") as fh:
        fh.write("USE per_panel_by_bit\\ ON THE MASSO: one file per panel per bit, run in order 1, 2, 3 (, 4).\n"
                 "  Before each file: load the bit its name says, zero Z on the SPOILBOARD, keep X/Y. The per_panel\\\n"
                 "  files rely on the controller pausing at M0 (now with a MSG line) and can stop with no visible prompt.\n\n")
        fh.write("Bits: T2 = 1/4in DOWNCUT, T4 = 1/4in UPCUT (same 6.35 mm diameter), T3 = 30deg V-bit (slat mat only).\n"
                 "Re-zero Z on the spoilboard after every bit change (no tool-length offset in the files).\n"
                 "The toolpaths are the checked ones in cam\\param_v2\\per_op; only the bit and the order differ, except:\n"
                 "  *_Finish_Stop1mm: the downcut finish with every Z below 1.0 mm raised to 1.0 mm (it stops 1 mm above the bottom).\n"
                 "  *_Release: the unchanged finish path at full depth with the upcut: it takes the last 1 mm (same tabs).\n"
                 "Per panel: T2 downcut pockets -> T4 upcut profile roughing -> T2 downcut finish (stop 1 mm) -> T4 upcut release.\n\n")
        cur = None
        for job, f in summary:
            if job != cur:
                fh.write("\n%s %s\n" % (PANEL[job], job))
                cur = job
            fh.write("  %s\n" % f)
    print(out, len(summary), "op files,", len(jobs), "panel files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "optimized_by_bit")

# NC set for ONE 1/4 in COMPRESSION bit (T5) (Max, 2026-12-11): the checked toolpaths in
# cam\param_v2\per_op, unchanged (same geometry, roughing passes + one full-depth finish pass, same tabs),
# with only the tool number changed, joined ONE FILE PER PIECE (all cuts of that part in run order).
# The full-depth finish pass is where the compression bit pays off: its down-cut top shears the top face,
# its up-cut tip the bottom face. The slat mat (P5) still starts with the V-bit (T3), then MSG + M0 + T5.
#   python cam\export_nc_compression.py [set name]
import os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from export_nc_bybit import SRC, PANEL, spindle_once, HERE

BIT = {"T5": "1/4in COMPRESSION", "T3": "30deg V-bit"}


def main(name):
    out = os.path.join(HERE, "param_v2", name, "per_piece")
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    files = sorted(f for f in os.listdir(SRC) if f.endswith(".nc"))
    jobs = {}
    for f in files:
        jobs.setdefault(f.split("-")[0], []).append(f)
    n_files = 0
    for job, fs in jobs.items():
        fs.sort(key=lambda f: int(re.match(r".*?-(\d+)_", f).group(1)))
        pieces = {}
        for f in fs:
            base = re.sub(r"^.*?-\d+_T\d_", "", f)
            part = re.match(r"(?:Pocket|Profile|VGroove)_([A-Za-z0-9]+)", base).group(1)
            text = open(os.path.join(SRC, f), encoding="utf-8").read()
            text = re.sub(r"^T2 M6$", "T5 M6", text, flags=re.M).replace("T2 1/4in flat", "T5 1/4in COMPRESSION")
            pieces.setdefault(part, []).append((f[:-3], text))
        for k, (part, ops) in enumerate(pieces.items(), 1):
            body = ["(%s %s - PART %s: all its cuts in run order with ONE 1/4in COMPRESSION bit, T5."
                    " Zero Z on the SPOILBOARD.)" % (PANEL[job], job, part)]
            cur = None
            for j, (nm, text) in enumerate(ops):
                body.append("(===== %s =====)" % nm)
                for ln in text.splitlines():
                    st = ln.strip()
                    m = re.match(r"^T(\d+) M6$", st)
                    if m and cur is not None and "T" + m.group(1) != cur:
                        t = "T" + m.group(1)
                        body.append("(BIT CHANGE: LOAD %s %s, RE-ZERO Z ON THE SPOILBOARD, THEN CYCLE START)" % (t, BIT[t]))
                        body.append("MSG LOAD %s COMPRESSION ZERO Z" % t if t == "T5" else "MSG LOAD %s VBIT ZERO Z" % t)
                        body.append("M0")
                    if m:
                        cur = "T" + m.group(1)
                    if st == "M30" and j < len(ops) - 1:
                        continue
                    body.append(ln)
            with open(os.path.join(out, "%s_%d_%s.nc" % (PANEL[job], k, part)), "w", encoding="utf-8", newline="\r\n") as fh:
                fh.write("\n".join(spindle_once(body)) + "\n")
            n_files += 1
    print(out, n_files, "piece files")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "optimized_compression")

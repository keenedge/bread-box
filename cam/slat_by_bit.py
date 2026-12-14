# One NC file per bit for the slat-blank jobs (Max, 2026-12-14). Each make_slat_*.py job is a list of
# bit stages; write_by_bit() writes stage k as <name>_<k>_of_<n>_<T>_<BIT>.nc next to the combined file.
# Every file starts the spindle on its own bit and ends with M5 + M30. Run them in number order and
# re-zero Z on the spoilboard after each bit change. The blank must NOT move between files.
import os

BITS = {"T5": ("COMPRESSION", "1/4in compression"), "T6": ("VBIT", "90deg V-bit"),
        "T7": ("VBIT60", "60deg V-bit")}


def write_by_bit(out_dir, name, comments, stages, safe_in, newline="\r\n"):
    """stages: [(tool, body_lines)]. comments: header comment lines shared by every file.
    safe_in: the safe Z line value, already formatted in inches."""
    paths = []
    n = len(stages)
    for k, (tool, body) in enumerate(stages, 1):
        tag, label = BITS[tool]
        fname = "%s_%d_of_%d_%s_%s.nc" % (name, k, n, tool, tag)
        g = ["(%s: file %d of %d, %s %s only)" % (name, k, n, tool, label)]
        g += comments
        if k > 1:
            g.append("(Run after file %d. Do not move the blank. Load %s, re-zero Z on the spoilboard.)" % (k - 1, tool))
        g += ["G17 G54 G40 G80 G90 G94 G20", "G0 Z%s" % safe_in, "M5", "%s M6" % tool, "M3 S18000",
              "MSG %s %s ZERO Z ON SPOILBOARD" % (tool, tag)]
        g += body
        g += ["G0 Z%s" % safe_in, "M5", "G17 G54 G90 G80 G40", "M30"]
        p = os.path.join(out_dir, fname)
        with open(p, "w", newline=newline) as fh:
            fh.write("\n".join(g) + "\n")
        paths.append(fname)
    return paths

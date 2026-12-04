# Writes the RUN ORDER block of README_CAM.txt from cam_ops.json and per_op\check_report.txt.
#   python readme_cam_runorder.py      (prints it; replace the block in README_CAM.txt between the
#                                       "RUN ORDER" and "PASSES" headings)

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4


def block():
    ops = json.load(open(os.path.join(HERE, "cam_ops.json")))
    rep = open(os.path.join(HERE, "param_v2", "per_op", "check_report.txt")).read().splitlines()
    mins, per = {}, {}
    job = None
    for ln in rep:
        m = re.match(r"(\S+)\s+blank .* estimated (\d+) min", ln)
        if m:
            job = m.group(1)
            mins[job] = int(m.group(2))
            continue
        m = re.match(r"\s+(\d\d_\S+)\s+deepest Z\s+(-?[\d.]+) mm .*?\s([\d.]+) min\s+(.*)$", ln)
        if m and job:
            per[(job, m.group(1))] = (float(m.group(2)), float(m.group(3)), m.group(4))
    out = []
    for job, rows in ops.items():
        extra = ""
        if job == "J7_SlatStrips":
            extra = ", per blank; run it on 6 blanks"
        out.append("%s (about %d min%s)" % (job, mins.get(job, 0), extra))
        for r in rows:
            z, t, ok = per.get((job, r["label"]), (r["final"], 0.0, "?"))
            note = ""
            if r["tabs"]:
                note = "  %d tabs" % r["tabs"]
            if r["tool"] == 3:
                note = "  T3 V-bit: CHANGE TOOL"
            if job == "J7_SlatMat" and r["tool"] == 2 and r["label"].startswith("02"):
                note = "  T2: CHANGE TOOL back"
            out.append("  %-56s Z %5.1f mm (%7.4f in) %5.1f min%s%s" % (
                r["label"], z, z / IN, t, note, "" if ok == "OK" else "   CHECK: " + ok))
    return "\n".join(out), mins


if __name__ == "__main__":
    text, mins = block()
    print(text)
    print(mins)

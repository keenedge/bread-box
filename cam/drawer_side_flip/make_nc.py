# Second CNC setup for the two drawer sides: the runner groove along the OUTSIDE face.
# J12_Drawer machines the inside face (bottom groove, back dado, board rabbet) and cuts the sides
# free. Then flip each side outside face up and run this file once per side.
#
#   python make_nc.py   ->  J12_DrawerSideFlip_RunnerGroove.nc
#
# Setup (same zero convention as every other job):
#   Z0 = top of the spoilboard (the side is 12 mm thick, so its top face is Z 12).
#   Lay the side OUTSIDE FACE UP with its BOTTOM edge (the edge nearest the drawer bottom groove)
#   against a straight fence on Y0 and one end against a stop on X0. Left and right sides use the
#   same file: the groove is measured from the bottom edge and runs out both ends.
#   Hold it with clamps or double-sided tape outside Y 15..30 mm (the cutter passes there).
# Sizes come from BreadBox_param_v2 (Dims): DrawerSideLen, RunnerUp, RunnerH, DrawerGrooveW,
# DrawerGrooveDepth. Change them here if the model changes.

import os

IN = 25.4
SIDE_LEN = 231.8        # DrawerSideLen
THICK = 12.0            # DrawerWall
GROOVE_TOP = 19.0 + 6.6 # RunnerUp + RunnerH: the groove's top wall, from the bottom edge (runner bears here)
GROOVE_W = 7.2          # DrawerGrooveW (runner 6.6 + 0.6 play)
DEPTH = 5.0             # DrawerGrooveDepth
TOOL = 6.35             # T2 1/4in flat
RPM, FEED, PLUNGE = 18000, 145.0, 35.0   # in/min, as the other jobs
STEP = 2.5              # depth per roughing pass (as the tambour groove)
FINISH = 0.3            # wall stock left by roughing
RUNOUT = 8.0            # start and end this far past each end of the side
SAFE = THICK + 5.0

y_lo = GROOVE_TOP - GROOVE_W          # 18.4
y_hi = GROOVE_TOP                     # 25.6
r = TOOL / 2
floor = THICK - DEPTH                 # 7.0
x0, x1 = -RUNOUT, SIDE_LEN + RUNOUT


def i(v):
    return "%.4f" % (v / IN)


out = ["(J12_DrawerSideFlip - runner groove on the OUTSIDE face of each drawer side)",
       "(Run once per side. Side outside face up, bottom edge on the Y0 fence, one end on the X0 stop.)",
       "(Z0 = spoilboard top. Groove %.1f wide x %.1f deep, Y %.1f..%.1f mm from the bottom edge.)" % (GROOVE_W, DEPTH, y_lo, y_hi),
       "(T2 1/4in flat, %d rpm, %g in/min, plunge %g in/min.)" % (RPM, FEED, PLUNGE),
       "G17 G54 G40 G80 G90 G94 G20",
       "G0 Z%s" % i(SAFE),
       "M5", "T2 M6", "M3 S%d" % RPM]

# roughing: two lanes, walls left at FINISH, stepping down; plunges happen in the air past the end
lanes = [y_lo + r + FINISH, y_hi - r - FINISH]
z = THICK
levels = []
while z - STEP > floor + 1e-6:
    z -= STEP
    levels.append(z)
levels.append(floor)
out.append("(roughing)")
for z in levels:
    out += ["G0 X%s Y%s" % (i(x0), i(lanes[0])), "G0 Z%s" % i(THICK + 1.0),
            "G1 Z%s F%.1f" % (i(z), PLUNGE),
            "G1 X%s F%.1f" % (i(x1), FEED),
            "G1 Y%s" % i(lanes[1]),
            "G1 X%s" % i(x0),
            "G0 Z%s" % i(SAFE)]
# finish: one full-depth climb pass on each wall (M3: wall on the right of the travel)
out.append("(finish walls, full depth)")
for y, a, b in ((y_lo + r, x0, x1), (y_hi - r, x1, x0)):
    out += ["G0 X%s Y%s" % (i(a), i(y)), "G0 Z%s" % i(THICK + 1.0),
            "G1 Z%s F%.1f" % (i(floor), PLUNGE),
            "G1 X%s F%.1f" % (i(b), FEED),
            "G0 Z%s" % i(SAFE)]
out += ["G0 X0 Y0", "M5", "G17 G54 G90 G80 G40", "M30", ""]

here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, "J12_DrawerSideFlip_RunnerGroove.nc")
with open(path, "w", newline="\r\n") as f:
    f.write("\n".join(out))
print(path, len(out), "lines")

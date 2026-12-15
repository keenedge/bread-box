# Slat chamfer job, OPTION 2: the CNC also cuts the slats apart (Max, 2026-12-11). Option 1 (table saw) is
# make_slat_chamfer.py. Same blank.
# Slat chamfer job (Max, 2026-12-11): one resawn 4/4 blank, 430 x 146 x 7.0 mm (5.75 in wide), grain along X.
# A 90 deg V-bit (T6) cuts a V 4.0 mm deep on every slat boundary and on the outer edge of the two end
# slats, on a 15.2 mm pitch (12.0 slat + 3.2 mm table-saw kerf). Ripping down the centre of each V leaves
# each slat 12.0 wide with a 2.4 x 45 deg chamfer on both top edges (7.2 mm flat), full length.
# Z0 = TOP OF THE SPOILBOARD, like every other file: the V bottom is Z 3.0 for a 7.0 mm blank
# (a blank 0.2 mm thick makes each chamfer 0.2 mm bigger). X0 Y0 = lower-left corner of the blank.
#   python cam\make_slat_chamfer_cncsplit.py -> per_piece\P4_SlatBlank_90V_Chamfer_CNCSplit.nc (both bits, M0 between),
#   its one-file-per-bit copies _1_of_2_T6_VBIT.nc + _2_of_2_T5_COMPRESSION.nc, and slat_chamfer_cncsplit_layout.svg
import os

from slat_by_bit import write_by_bit

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "param_v2", "optimized_compression", "per_piece")
L, W, T = 430.0, 146.0, 7.0          # blank
SLATS, KERF, SLAT = 7, 6.35, 12.0          # the 1/4in end mill is the kerf
PITCH = SLAT + KERF                          # 18.35
SLAT_LEN = 378.5
CHAMFER = 2.4
V_DEPTH = KERF / 2 + CHAMFER                 # 90 deg V: half-width = depth -> 5.575
PASSES = (2.0, 4.0, V_DEPTH)                 # V depth below the top
CUT_Z = (0.75, -0.2)                         # T5: first pass 6.25 mm (Max 2026-12-15), then through + 0.2
CUT_END = 10.0                               # through cuts stop 10 mm short of the blank ends (slats stay joined)
MFEED, MPLUNGE = 2000 / 25.4, 35.0
END = 12.0                           # V lines start/stop this far in from the blank ends (clamp there)
SAFE = 13.0                          # mm above the spoilboard
FEED, PLUNGE = 60.0, 20.0            # in/min (as the CAM's V-groove op)
IN = 1 / 25.4

span = SLATS * PITCH
y0 = (W - span) / 2
ys = [y0 + k * PITCH for k in range(SLATS + 1)]
assert ys[0] - V_DEPTH > 3 and W - ys[-1] - V_DEPTH > 3, "side margin"
x_slat0 = (L - SLAT_LEN) / 2
assert END < x_slat0 - 5


def f(v):
    return "%.4f" % (v * IN)


g = ["(P4 SLAT BLANK OPTION 2 - 90deg V CHAMFERS + CNC SPLIT, %d slats per blank, 430 x 146 x 7.0 mm, grain along X)" % SLATS,
     "(Z0 = TOP OF THE SPOILBOARD. X0 Y0 = lower-left corner of the blank. Load T6 90deg V-bit.)",
     "(V lines at Y %s mm, from X %.0f to %.0f: hold the blank by its ends, outside X %.0f and %.0f)"
     % (" ".join("%.1f" % y for y in ys), END, L - END, END, L - END),
     "(Then T5 1/4in end mill (compression) cuts down the centre of every V, through, from X %.0f to %.0f:)" % (CUT_END, L - CUT_END),
     "(the slats stay joined by 10 mm at each end; cut them free when trimming to 379 mm. 12.0 mm slats, 2.4 mm chamfers.)",
     "G17 G54 G40 G80 G90 G94 G20", "G0 Z%s" % f(SAFE), "M5", "T6 M6", "M3 S18000",
     "MSG T6 90V ZERO Z ON SPOILBOARD"]
vbody = []
for y in ys:
    a, b = (END, L - END)
    vbody += ["G0 X%s Y%s" % (f(a), f(y)), "G0 Z%s" % f(T + 2)]
    for d in PASSES:
        vbody += ["G1 Z%s F%.1f" % (f(T - d), PLUNGE), "G1 X%s F%.1f" % (f(b), FEED)]
        a, b = b, a
    vbody += ["G0 Z%s" % f(SAFE)]
cbody = []
for y in ys:
    a, b = (CUT_END, L - CUT_END)
    cbody += ["G0 X%s Y%s" % (f(a), f(y)), "G0 Z%s" % f(T + 2)]
    for z in CUT_Z:
        cbody += ["G1 Z%s F%.1f" % (f(z), MPLUNGE), "G1 X%s F%.1f" % (f(b), MFEED)]
        a, b = b, a
    cbody += ["G0 Z%s" % f(SAFE)]
g += vbody
g += ["(BIT CHANGE: LOAD T5 1/4in COMPRESSION, RE-ZERO Z ON THE SPOILBOARD, THEN CYCLE START)",
      "MSG LOAD T5 COMPRESSION ZERO Z", "M5", "M0", "T5 M6", "M3 S18000"]
g += cbody
g += ["G0 Z%s" % f(SAFE), "M5", "G17 G54 G90 G80 G40", "M30"]
with open(os.path.join(OUT, "P4_SlatBlank_90V_Chamfer_CNCSplit.nc"), "w", newline="\r\n") as fh:
    fh.write("\n".join(g) + "\n")
# the same job as one file per bit: _1_of_2_T6_VBIT.nc then _2_of_2_T5_COMPRESSION.nc
print(write_by_bit(OUT, "P4_SlatBlank_90V_Chamfer_CNCSplit", [g[1].replace(" Load T6 90deg V-bit.", "")] + g[2:5], [("T6", vbody), ("T5", cbody)], f(SAFE)))

# layout svg, 2 px per mm
s = 2
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial" font-size="11">'
       % (L * s + 40, W * s + 90), '<rect width="100%" height="100%" fill="white"/>',
       '<g transform="translate(20,30)">',
       '<rect x="0" y="0" width="%g" height="%g" fill="#f3e3c3" stroke="black"/>' % (L * s, W * s)]
for k in range(SLATS):
    yc = (ys[k] + ys[k + 1]) / 2
    svg.append('<rect x="%g" y="%g" width="%g" height="%g" fill="#e0c896" stroke="#8a6d3b"/>'
               % (x_slat0 * s, (W - yc - SLAT / 2) * s, SLAT_LEN * s, SLAT * s))
    svg.append('<text x="%g" y="%g" text-anchor="middle">slat %d (12 x 379)</text>'
               % (L * s / 2, (W - yc) * s + 4, k + 1))
for y in ys:
    svg.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="red" stroke-width="2"/>'
               % (END * s, (W - y) * s, (L - END) * s, (W - y) * s))
for x in (0, L - END):
    svg.append('<rect x="%g" y="0" width="%g" height="%g" fill="#888" fill-opacity="0.3"/>' % (x * s, END * s, W * s))
svg += ['<text x="0" y="-10">P4 slat blank 430 x 146 x 7.0 mm (resawn 4/4, 5.75 in), grain along X. Red: 90deg V 5.6 mm deep, then T5 1/4in cut through (10 mm short of the ends), '
        '18.35 mm pitch. Grey: clamp zones.</text>',
        '<text x="0" y="%g">V lines at Y %s mm. 7 slats 12 x 7, 2.4 mm chamfers.'
        ' 3 blanks = 21 slats (19 + 2 spare).</text>' % (W * s + 22, ", ".join("%.1f" % y for y in ys)),
        '<text x="0" y="%g">Slats 379 long, centred: X %.2f to %.2f. Cut free and trim both ends.</text>'
        % (W * s + 40, x_slat0, x_slat0 + SLAT_LEN), '</g></svg>']
with open(os.path.join(OUT, "slat_chamfer_cncsplit_layout.svg"), "w") as fh:
    fh.write("\n".join(svg))
print("V lines", [round(y, 1) for y in ys], "side margin", round(ys[0], 1))

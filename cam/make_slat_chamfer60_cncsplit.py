# Slat chamfer job, CNC split, for a 60 deg V-bit (Max, 2026-12-14). Same blank, slats and T5 split as
# make_slat_chamfer_cncsplit.py (90 deg V, T6); this one is for a 60 deg V-bit, loaded as T7.
# A 60 deg V can't make a 45 deg chamfer: its walls are 30 deg off vertical. The chamfer keeps the same
# 2.4 mm width on the top face (same look and gap between slats) and so runs CHAMFER / tan 30 = 4.16 mm deep.
# A single centred V would need to be 9.7 mm deep (through the 7 mm blank), so each line gets TWO V passes,
# one per slat edge: the tip runs on the edge of the 1/4in kerf, 4.16 mm down, and its outer wall cuts the
# chamfer; its inner wall only cuts wood the T5 split then removes.
# Z0 = TOP OF THE SPOILBOARD. X0 Y0 = lower-left corner of the blank.
#   python cam\make_slat_chamfer60_cncsplit.py -> per_piece\P4_SlatBlank_60V_Chamfer_CNCSplit_1_of_2_T7_VBIT60.nc
#                                                 + _2_of_2_T5_COMPRESSION.nc + slat_chamfer60_cncsplit_layout.svg
import math
import os

from slat_by_bit import write_by_bit

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "param_v2", "optimized_compression", "per_piece")
L, W, T = 430.0, 146.0, 7.0                  # blank
SLATS, KERF, SLAT = 7, 6.35, 12.0            # the 1/4in end mill is the kerf
PITCH = SLAT + KERF                          # 18.35, as the 90 deg file
SLAT_LEN = 378.5
CHAMFER = 2.4                                # width on the top face
HALF = math.radians(30)                      # 60 deg V: wall 30 deg off vertical
V_DEPTH = CHAMFER / math.tan(HALF)           # 4.157 below the top
TIP_OFF = KERF / 2                           # tip on the kerf edge
PASSES = (2.0, V_DEPTH)
CUT_Z = (0.75, -0.2)                         # T5: first pass 6.25 mm (Max 2026-12-15), then through + 0.2
CUT_END = 10.0
MFEED, MPLUNGE = 2000 / 25.4, 35.0
END = 12.0
SAFE = 13.0
FEED, PLUNGE = 60.0, 20.0
IN = 1 / 25.4

ys = [(W - SLATS * PITCH) / 2 + k * PITCH for k in range(SLATS + 1)]
assert ys[0] - TIP_OFF - CHAMFER > 3 and W - ys[-1] - TIP_OFF - CHAMFER > 3, "side margin"
x_slat0 = (L - SLAT_LEN) / 2


def f(v):
    return "%.4f" % (v * IN)


comments = [
    "(Z0 = TOP OF THE SPOILBOARD. X0 Y0 = lower-left corner of the blank. Blank 430 x 146 x 7.0 mm, grain along X.)",
    "(Slat lines at Y %s mm. T7 60deg V: 2 passes per line, tip at Y line -/+ %.3f, %.2f mm deep, X %.0f to %.0f)"
    % (" ".join("%.1f" % y for y in ys), TIP_OFF, V_DEPTH, END, L - END),
    "(Then T5 1/4in compression cuts through on each line, X %.0f to %.0f; slats stay joined 10 mm at each end.)"
    % (CUT_END, L - CUT_END),
    "(%d slats 12.0 wide, chamfers 2.4 wide x %.2f deep (60 deg). Hold the blank by its ends, outside X 12 and 418.)"
    % (SLATS, V_DEPTH),
]
vbody = []
for y in ys:
    for side in (-1, 1):
        yt = y + side * TIP_OFF
        a, b = END, L - END
        vbody += ["G0 X%s Y%s" % (f(a), f(yt)), "G0 Z%s" % f(T + 2)]
        for d in PASSES:
            vbody += ["G1 Z%s F%.1f" % (f(T - d), PLUNGE), "G1 X%s F%.1f" % (f(b), FEED)]
            a, b = b, a
        vbody.append("G0 Z%s" % f(SAFE))
cbody = []
for y in ys:
    a, b = CUT_END, L - CUT_END
    cbody += ["G0 X%s Y%s" % (f(a), f(y)), "G0 Z%s" % f(T + 2)]
    for z in CUT_Z:
        cbody += ["G1 Z%s F%.1f" % (f(z), MPLUNGE), "G1 X%s F%.1f" % (f(b), MFEED)]
        a, b = b, a
    cbody.append("G0 Z%s" % f(SAFE))
print(write_by_bit(OUT, "P4_SlatBlank_60V_Chamfer_CNCSplit", comments, [("T7", vbody), ("T5", cbody)], f(SAFE)))

s = 2
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial" font-size="11">'
       % (L * s + 40, W * s + 90), '<rect width="100%" height="100%" fill="white"/>',
       '<g transform="translate(20,30)">',
       '<rect x="0" y="0" width="%g" height="%g" fill="#f3e3c3" stroke="black"/>' % (L * s, W * s)]
for k in range(SLATS):
    yc = (ys[k] + ys[k + 1]) / 2
    svg.append('<rect x="%g" y="%g" width="%g" height="%g" fill="#e0c896" stroke="#8a6d3b"/>'
               % (x_slat0 * s, (W - yc - SLAT / 2) * s, SLAT_LEN * s, SLAT * s))
    svg.append('<text x="%g" y="%g" text-anchor="middle">slat %d (12 x 379)</text>' % (L * s / 2, (W - yc) * s + 4, k + 1))
for y in ys:
    for side in (-1, 1):
        yy = y + side * TIP_OFF
        svg.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="red" stroke-width="1.5"/>'
                   % (END * s, (W - yy) * s, (L - END) * s, (W - yy) * s))
    svg.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="blue" stroke-width="1" stroke-dasharray="6,4"/>'
               % (CUT_END * s, (W - y) * s, (L - CUT_END) * s, (W - y) * s))
for x in (0, L - END):
    svg.append('<rect x="%g" y="0" width="%g" height="%g" fill="#888" fill-opacity="0.3"/>' % (x * s, END * s, W * s))
svg += ['<text x="0" y="-10">P4 slat blank 430 x 146 x 7.0 mm. Red: T7 60deg V tip paths, %.2f mm deep (2 per line). '
        'Blue dashed: T5 1/4in through cuts. Grey: clamp zones.</text>' % V_DEPTH,
        '<text x="0" y="%g">Lines at Y %s mm. 7 slats 12 x 7, chamfers 2.4 wide x %.2f deep (60 deg).</text>'
        % (W * s + 22, ", ".join("%.1f" % y for y in ys), V_DEPTH),
        '<text x="0" y="%g">Slats 379 long, centred: X %.2f to %.2f. Cut free and trim both ends.</text>'
        % (W * s + 40, x_slat0, x_slat0 + SLAT_LEN), '</g></svg>']
with open(os.path.join(OUT, "slat_chamfer60_cncsplit_layout.svg"), "w") as fh:
    fh.write("\n".join(svg))
print("V depth %.3f, tip offset %.3f, lines" % (V_DEPTH, TIP_OFF), [round(y, 2) for y in ys])

"""3/4in x 7mm slats with 2mm 45deg chamfers, cut from a 5 7/8 x 19in x 7mm blank.
File 1: T6 90deg V-bit runs a closed loop around each 1/4in slot outline (tip 0.5mm inside the slot
edge, 2.5mm deep), so both long edges and the round ends get a 2mm x 45deg chamfer.
File 2: T5 1/4in compression cuts the slot down each gap centreline, through. Slats stay joined at the ends.
Z0 = top of spoilboard, X0 Y0 = lower-left corner of blank (X along the 19in length). Inch output, MASSO."""
import os
IN = 25.4
STOCK_X, STOCK_Y, STOCK_Z = 19 * IN, (5 + 7 / 8) * IN, 7.0
SLAT, GAP, CHAMF = 0.75 * IN, 0.25 * IN, 2.0
N = 5                                   # 5 slats need 6 gap cuts (outer edges cut too)
SPAN = N * SLAT + (N + 1) * GAP
y0 = (STOCK_Y - SPAN) / 2 + GAP / 2      # first gap centreline
LINES = [y0 + i * (SLAT + GAP) for i in range(N + 1)]
X_A, X_B = 1.5 * IN, STOCK_X - 1.5 * IN  # tool centre runs 16in, centred on the 19in; ~35mm solid at each end
TIP_IN = 0.5                             # V tip runs this far inside the slot edge (no tip mark on the slat)
V_OFF = GAP / 2 - TIP_IN                 # loop offset from the gap centreline: 2.675mm
V_DEPTH = CHAMF + TIP_IN                 # 90deg V: 2.5mm deep leaves 2mm x 2mm at the slot wall
V_Z = [STOCK_Z - 1.25, STOCK_Z - V_DEPTH]
E_Z = [4.8, 2.4, -0.2]
SAFE, CLEAR = 13.0, 9.0
f = lambda mm: f"{mm / IN:.4f}"
out = os.path.dirname(os.path.abspath(__file__))

def header(n, tool, extra):
    slat_lo = [l + GAP / 2 for l in LINES[:-1]]
    h = [f"(P4_Slat19_Chamfer2_90V: file {n} of 2, {tool})",
         "(Stock 5 7/8 x 19in x 7mm. Z0 = TOP OF THE SPOILBOARD. X0 Y0 = lower-left corner of the blank, X along the 19in.)",
         f"(Gap lines at Y {' '.join(f'{l:.2f}' for l in LINES)} mm, tool centre X {X_A:.1f} to {X_B:.1f} mm: hold the blank outside X {X_A-5:.0f} and {X_B+5:.0f})",
         f"(5 slats 19.05mm / 0.750in wide, 2mm x 45deg chamfer both top edges. Slat edges start at Y {' '.join(f'{s:.2f}' for s in slat_lo)} mm)",
         f"(Slats stay joined by ~{X_A-GAP/2:.0f}mm at each end: crosscut to length. Outer {LINES[0]-GAP/2:.1f}mm strips each side are waste.)"]
    return h + extra + ["G17 G54 G40 G80 G90 G94 G20", f"G0 Z{f(SAFE)}", "M5"]

def vloops(zs, fz, fxy):
    """Closed stadium loop around each slot: along Y-off, arc round the X_B end, back along Y+off, arc round X_A."""
    g = []
    for y in LINES:
        lo, hi = y - V_OFF, y + V_OFF
        g += [f"G0 X{f(X_A)} Y{f(lo)}", f"G0 Z{f(CLEAR)}"]
        for z in zs:
            g += [f"G1 Z{f(z)} F{fz}",
                  f"G1 X{f(X_B)} Y{f(lo)} F{fxy}",
                  f"G3 X{f(X_B)} Y{f(hi)} I0.0000 J{f(V_OFF)}",
                  f"G1 X{f(X_A)} Y{f(hi)}",
                  f"G3 X{f(X_A)} Y{f(lo)} I0.0000 J{f(-V_OFF)}"]
        g.append(f"G0 Z{f(SAFE)}")
    return g

def passes(zs, fz, fxy):
    g = []
    for y in LINES:
        g += [f"G0 X{f(X_A)} Y{f(y)}", f"G0 Z{f(CLEAR)}"]
        at_a = True
        for z in zs:
            g.append(f"G1 Z{f(z)} F{fz}")
            g.append(f"G1 X{f(X_B if at_a else X_A)} F{fxy}")
            at_a = not at_a
        g.append(f"G0 Z{f(SAFE)}")
    return g

end = [f"G0 Z{f(SAFE)}", "M5", "G17 G54 G90 G80 G40", "M30"]
v = header(1, "T6 90deg V-bit only (3/8in, needs >= 5.5mm cutting diameter)",
           [f"(V loop {V_OFF:.3f}mm each side of the gap line, tip Z {V_Z[-1]:.3f}mm = {V_DEPTH:.3f}mm deep: 2mm chamfer on both slot edges and round the ends)"]) + \
    ["T6 M6", "M3 S18000", "MSG T6 VBIT ZERO Z ON SPOILBOARD"] + vloops(V_Z, "20.0", "60.0") + end
e = header(2, "T5 1/4in compression only",
           ["(Run after file 1. Do not move the blank. Load T5, re-zero Z on the spoilboard.)"]) + \
    ["T5 M6", "M3 S18000", "MSG T5 COMPRESSION ZERO Z ON SPOILBOARD"] + passes(E_Z, "35.0", "78.7") + end
for name, lines in [("1_of_2_T6_VBIT.nc", v), ("2_of_2_T5_COMPRESSION.nc", e)]:
    open(os.path.join(out, name), "w", newline="\r\n").write("\n".join(lines) + "\n")
print("lines", [round(l, 3) for l in LINES], "V depth", V_DEPTH, "loop off", V_OFF)

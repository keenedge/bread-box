# Slat option 3 (Max, 2026-12-11): 10 mm thick slats, 12 mm wide, with 7 mm thick tenons at both ends.
# The extra 3 mm is on the SHOW side; the back stays flat for the canvas and flush with the tenons.
# Blank 430 x 146 x 10 mm, grain along X, show face UP. Two files:
#   P4_Slat10_Tenon_90V_Saw.nc       T5 tenons, T6 V chamfers 4.0 deep on 15.2 pitch (8 slats); rip on the
#                                    table saw (3.2 kerf)
#   P4_Slat10_Tenon_90V_CNCSplit.nc  T5 tenons, T6 V chamfers 5.6 deep on 18.35 pitch (7 slats), T5 cuts the
#                                    slats apart, 10 mm short of the blank ends
# Slat 378.5 long, centred: tenons 5.5 long (4 in the groove + 1.5 shoulder gap), body 367.5.
# Each job is also written as one file per bit: <name>_1_of_N_T5_COMPRESSION.nc, _2_of_N_T6_VBIT.nc, ...
# Z0 = TOP OF THE SPOILBOARD. X0 Y0 = lower-left corner of the blank. T5 = 1/4in compression, T6 = 90deg V.
import os

from slat_by_bit import write_by_bit

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "param_v2", "optimized_compression", "per_piece")
L, W, T, TT = 430.0, 146.0, 10.0, 7.0        # blank, tenon thickness
SLAT, SLAT_LEN, TEN = 12.0, 378.5, 5.5
CHAMFER = 2.4
R = 6.35 / 2
END = 12.0                                   # V lines and pockets stay this far in from the blank ends
SAFE = 16.0
VFEED, VPLUNGE = 60.0, 20.0                  # in/min
MFEED, MPLUNGE = 2000 / 25.4, 35.0
IN = 1 / 25.4
X_S0 = (L - SLAT_LEN) / 2                    # slat ends 25.75 / 404.25
SH0, SH1 = X_S0 + TEN, L - X_S0 - TEN        # shoulders 31.25 / 398.75


def f(v):
    return "%.4f" % (v * IN)


def tenon_pockets():
    """T5: lower both end zones (X END..shoulder) to 7.0 mm, full width, lines across the grain."""
    g = ["(T5: tenon zones X %.1f-%.2f and %.2f-%.1f down to Z 7.0, 1 pass)" % (END, SH0, SH1, L - END)]
    for z in (TT,):                               # 3 mm deep: one pass (first pass <= 6.25 mm, Max 2026-12-15)
        for lo, hi in ((END + R, SH0 - R), (SH1 + R, L - END - R)):
            xs, x = [], lo
            while x < hi - 1e-6:
                xs.append(x)
                x += 3.0
            xs.append(hi)                            # last line on the shoulder
            if lo > L / 2:
                xs = xs[::-1]                          # finish each zone on its shoulder
                xs = sorted(xs)
            ya, yb = -R - 1, W + R + 1
            g += ["G0 Z%s" % f(SAFE), "G0 X%s Y%s" % (f(xs[0]), f(ya)), "G0 Z%s" % f(T + 2)]
            for i, x in enumerate(xs):
                y0_, y1_ = (ya, yb) if i % 2 == 0 else (yb, ya)
                if i:
                    g.append("G1 X%s F%.1f" % (f(x), MFEED))
                else:
                    g.append("G1 Z%s F%.1f" % (f(z), MPLUNGE))
                g.append("G1 Y%s F%.1f" % (f(y1_), MFEED))
            g.append("G0 Z%s" % f(SAFE))
    return g


def vlines(ys, depth):
    """T6: V on every line; body at the full top, tenon zones again from the tenon top (same chamfer)."""
    g = []
    passes = [d for d in (2.0, 4.0) if d < depth] + [depth]
    for y in ys:
        a, b = END, L - END
        g += ["G0 X%s Y%s" % (f(a), f(y)), "G0 Z%s" % f(T + 2)]
        for d in passes:
            g += ["G1 Z%s F%.1f" % (f(T - d), VPLUNGE), "G1 X%s F%.1f" % (f(b), VFEED)]
            a, b = b, a
        g.append("G0 Z%s" % f(SAFE))
        for lo, hi in ((END, SH0), (SH1, L - END)):
            a, b = lo, hi
            g += ["G0 X%s Y%s" % (f(a), f(y)), "G0 Z%s" % f(TT + 2)]
            for d in passes:
                g += ["G1 Z%s F%.1f" % (f(TT - d), VPLUNGE), "G1 X%s F%.1f" % (f(b), VFEED)]
                a, b = b, a
            g.append("G0 Z%s" % f(SAFE))
    return g


def change(t, name, msg):
    return ["(BIT CHANGE: LOAD %s %s, RE-ZERO Z ON THE SPOILBOARD, THEN CYCLE START)" % (t, name),
            "MSG %s" % msg, "M5", "M0", "%s M6" % t, "M3 S18000"]


def build(split):
    slats = 7 if split else 8
    pitch = SLAT + (6.35 if split else 3.2)
    depth = (3.175 if split else 1.6) + CHAMFER
    ys = [(W - slats * pitch) / 2 + k * pitch for k in range(slats + 1)]
    assert ys[0] - depth > 3
    name = "P4_Slat10_Tenon_90V_%s" % ("CNCSplit" if split else "Saw")
    g = ["(%s: 10 mm slats with 7 mm tenons, %d slats per blank 430 x 146 x 10 mm, grain along X, SHOW FACE UP)"
         % (name, slats),
         "(Z0 = TOP OF THE SPOILBOARD. X0 Y0 = lower-left corner. Hold the blank only within 8 mm of its ends.)",
         "(Slats %.2f to %.2f long, tenons 7.0 thick x 5.5 long, shoulders at X %.2f and %.2f)"
         % (X_S0, L - X_S0, SH0, SH1),
         "(V lines at Y %s mm, %.2f mm deep: 2.4 mm chamfers%s)"
         % (" ".join("%.2f" % y for y in ys), depth,
            "; T5 then cuts through on each, X 10 to 420" if split else "; rip down each V with a 3.2 mm kerf"),
         "G17 G54 G40 G80 G90 G94 G20", "G0 Z%s" % f(SAFE), "M5", "T5 M6", "M3 S18000",
         "MSG T5 COMPRESSION ZERO Z"]
    comments = g[1:4]
    stages = [("T5", tenon_pockets()), ("T6", vlines(ys, depth))]
    g += stages[0][1]
    g += change("T6", "90deg V-bit", "LOAD T6 90V ZERO Z")
    g += stages[1][1]
    if split:
        g += change("T5", "1/4in COMPRESSION", "LOAD T5 COMPRESSION ZERO Z")
        cut = []
        for y in ys:
            a, b = 10.0, L - 10.0
            cut += ["G0 X%s Y%s" % (f(a), f(y)), "G0 Z%s" % f(T + 2)]
            for z in (T - 6.25, -0.2):              # first pass 6.25 mm (Max 2026-12-15)
                cut += ["G1 Z%s F%.1f" % (f(z), MPLUNGE), "G1 X%s F%.1f" % (f(b), MFEED)]
                a, b = b, a
            cut.append("G0 Z%s" % f(SAFE))
        g += cut
        stages.append(("T5", cut))
    g += ["G0 Z%s" % f(SAFE), "M5", "G17 G54 G90 G80 G40", "M30"]
    with open(os.path.join(OUT, name + ".nc"), "w", newline="\r\n") as fh:
        fh.write("\n".join(g) + "\n")
    # the same job as one file per bit (T5 tenons, T6 V chamfers, [T5 split]), run in number order
    print(write_by_bit(OUT, name, comments, stages, f(SAFE)))
    # layout
    s = 2
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial" font-size="11">'
           % (L * s + 40, W * s + 110), '<rect width="100%" height="100%" fill="white"/>',
           '<g transform="translate(20,30)">',
           '<rect x="0" y="0" width="%g" height="%g" fill="#f3e3c3" stroke="black"/>' % (L * s, W * s)]
    for lo, hi in ((END, SH0), (SH1, L - END)):
        svg.append('<rect x="%g" y="0" width="%g" height="%g" fill="#4a90d9" fill-opacity="0.35"/>'
                   % (lo * s, (hi - lo) * s, W * s))
    for k in range(slats):
        yc = (ys[k] + ys[k + 1]) / 2
        svg.append('<rect x="%g" y="%g" width="%g" height="%g" fill="none" stroke="#8a6d3b"/>'
                   % (X_S0 * s, (W - yc - SLAT / 2) * s, SLAT_LEN * s, SLAT * s))
        svg.append('<text x="%g" y="%g" text-anchor="middle">slat %d</text>' % (L * s / 2, (W - yc) * s + 4, k + 1))
    for y in ys:
        svg.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="red" stroke-width="2"/>'
                   % (END * s, (W - y) * s, (L - END) * s, (W - y) * s))
    for x in (0, L - END):
        svg.append('<rect x="%g" y="0" width="%g" height="%g" fill="#888" fill-opacity="0.3"/>' % (x * s, END * s, W * s))
    svg += ['<text x="0" y="-10">%s: blank 430 x 146 x 10 mm, show face up, grain along X. Blue: tenon zones cut to 7.0 mm (T5). '
            'Red: 90deg V %.1f mm deep (T6). Grey: hold here.</text>' % (name, depth),
            '<text x="0" y="%g">%d slats 12 x 10 x 378.5, 7 x 5.5 tenons (shoulders at X %.2f / %.2f), 2.4 mm chamfers. %s</text>'
            % (W * s + 22, slats, SH0, SH1,
               "T5 then cuts through on each red line, X 10-420 (slats stay joined at the ends)." if split
               else "Rip down each red line with a 3.2 mm kerf."),
            '<text x="0" y="%g">3 blanks = %d slats (19 + %d spare). Trim the slat ends at X %.2f and %.2f.</text>'
            % (W * s + 40, 3 * slats, 3 * slats - 19, X_S0, L - X_S0), '</g></svg>']
    with open(os.path.join(OUT, name + "_layout.svg"), "w") as fh:
        fh.write("\n".join(svg))
    print(name, slats, "slats, V", round(depth, 3), "ys", [round(y, 2) for y in ys])


build(False)
build(True)

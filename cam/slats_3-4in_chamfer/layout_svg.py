"""Draw the toolpaths in the two NC files (top view + end section) as layout.svg."""
import os, re
d = os.path.dirname(os.path.abspath(__file__))
IN = 25.4
SX, SY, SZ = 19 * IN, 5.875 * IN, 7.0
def moves(fn):
    x = y = z = None; segs = []
    for ln in open(os.path.join(d, fn)):
        if ln.startswith("("): continue
        g = re.match(r"G([0123])\b", ln)
        v = {k: float(n) * IN for k, n in re.findall(r"([XYZ])(-?[\d.]+)", ln)}
        if not g or not v: continue
        nx, ny, nz = v.get("X", x), v.get("Y", y), v.get("Z", z)
        if x is not None and y is not None and z is not None:
            segs.append((g.group(1), x, y, z, nx, ny, nz))
        x, y, z = nx, ny, nz
    return segs
V = moves("1_of_2_T6_VBIT.nc"); E = moves("2_of_2_T5_COMPRESSION.nc")
vcut = [s for s in V if s[0] == "1" and s[2] == s[5] and s[1] != s[4]]
ecut = [s for s in E if s[0] == "1" and s[2] == s[5] and s[1] != s[4]]
vdeep = min(s[3] for s in vcut)
_gaps = sorted({round(s[2], 3) for s in ecut})
voff = min(abs(s[2] - g) for s in vcut for g in _gaps)          # V loop offset from the gap centreline
vhalf = voff + (SZ - vdeep)                                     # 90deg V: outer edge of the chamfer at the top
R = 0.125 * IN
S, M = 2.0, 30                                                  # px per mm, margin
W = SX * S + 2 * M + 60; H0 = SY * S
px = lambda x: M + x * S; py = lambda y: M + H0 - y * S        # Y up
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H0 + 230:.0f}" font-family="sans-serif" font-size="12">',
     '<rect width="100%" height="100%" fill="white"/>',
     f'<text x="{M}" y="20" font-size="15" font-weight="bold">3/4in x 7mm slats, 2mm x 45deg chamfer: 5 7/8 x 19in x 7mm blank (top view, X0 Y0 lower-left)</text>',
     f'<rect x="{px(0)}" y="{py(SY)}" width="{SX*S}" height="{H0}" fill="#f3e3c3" stroke="black"/>']
lines = sorted({round(s[2], 3) for s in ecut})
for y in lines:
    xa = min(min(s[1], s[4]) for s in ecut if round(s[2], 3) == y); xb = max(max(s[1], s[4]) for s in ecut if round(s[2], 3) == y)
    # V-bit footprint at final depth (chamfer edge), then the through slot
    o.append(f'<rect x="{px(xa - vhalf)}" y="{py(y + vhalf)}" width="{(xb - xa + 2*vhalf)*S}" height="{2*vhalf*S}" rx="{vhalf*S}" fill="#e39b3b"/>')
    o.append(f'<rect x="{px(xa - R)}" y="{py(y + R)}" width="{(xb - xa + 2*R)*S}" height="{2*R*S}" rx="{R*S}" fill="#333"/>')
    o.append(f'<line x1="{px(xa)}" y1="{py(y)}" x2="{px(xb)}" y2="{py(y)}" stroke="#2bd" stroke-width="1" stroke-dasharray="6 3"/>')
    o.append(f'<text x="{px(SX)+4}" y="{py(y)+4}" font-size="10">Y {y:.2f}</text>')
for i in range(len(lines) - 1):
    yc = (lines[i] + lines[i + 1]) / 2
    o.append(f'<text x="{px(SX/2)}" y="{py(yc)+4}" text-anchor="middle" font-size="11">slat {i+1}: {lines[i+1]-lines[i]-2*R:.2f} mm (3/4in)</text>')
xa = min(min(s[1], s[4]) for s in ecut)
o.append(f'<text x="{px(2)}" y="{py(SY/2)}" font-size="10" transform="rotate(-90 {px(4)} {py(SY/2)})">bridge ~{xa-R:.0f}mm</text>')
y = py(0) + 22
for c, t in [("#2bd", "T5 tool centreline, X 38.1 to 444.5 mm = 16in, centred (T6 loops round the slot)"),
             ("#e39b3b", f"file 1, T6 90deg V-bit loop {voff:.3f} mm each side of the centreline, tip Z {vdeep:.3f} mm, 2 passes: chamfer {2*vhalf:.2f} mm across"),
             ("#333", "file 2, T5 1/4in compression: through to Z -0.2 mm, 3 passes")]:
    o.append(f'<rect x="{M}" y="{y-10}" width="22" height="10" fill="{c}"/><text x="{M+30}" y="{y}">{t}</text>'); y += 18
# end section, scaled up, first two gaps
k = 8.0; y0 = y + 30; ox = M
o.append(f'<text x="{ox}" y="{y0-12}" font-weight="bold">End section, 8x scale (Y left to right, Z up), from Y 0 to Y {lines[2]+15:.0f}</text>')
sec_w = lines[2] + 15; base = y0 + SZ * k + 10
X = lambda yy: ox + yy * k; Z = lambda zz: base - zz * k
pts = [(0, 0), (0, SZ)]
for y in lines[:3]:
    pts += [(y - vhalf, SZ), (y - R, SZ - (vhalf - R)), (y - R, 0), (y + R, 0), (y + R, SZ - (vhalf - R)), (y + vhalf, SZ)]
pts += [(sec_w, SZ), (sec_w, 0)]
# draw material as separate polygons between slots
cuts = [lines[0], lines[1], lines[2]]
edges = [0] + sum([[y - R, y + R] for y in cuts], []) + [sec_w]
for i in range(0, len(edges), 2):
    a, b = edges[i], edges[i + 1]
    poly = []
    poly.append((a, 0))
    if i > 0: poly += [(a, SZ - (vhalf - R)), (a + (vhalf - R), SZ)]
    else: poly.append((a, SZ))
    if i + 2 < len(edges): poly += [(b - (vhalf - R), SZ), (b, SZ - (vhalf - R))]
    else: poly.append((b, SZ))
    poly.append((b, 0))
    o.append('<polygon points="' + " ".join(f"{X(p):.1f},{Z(q):.1f}" for p, q in poly) + '" fill="#f3e3c3" stroke="black"/>')
for y in cuts:
    h = SZ - vdeep
    for c in (y - voff, y + voff):    # the V-bit at each side of its loop
        o.append(f'<polyline points="{X(c-h):.1f},{Z(SZ):.1f} {X(c):.1f},{Z(vdeep):.1f} {X(c+h):.1f},{Z(SZ):.1f}" fill="none" stroke="#e39b3b" stroke-dasharray="4 3"/>')
    o.append(f'<rect x="{X(y-R):.1f}" y="{Z(SZ):.1f}" width="{2*R*k:.1f}" height="{(SZ+0.2)*k:.1f}" fill="none" stroke="#333" stroke-dasharray="2 2"/>')
o.append(f'<line x1="{X(0)}" y1="{Z(0)}" x2="{X(sec_w)}" y2="{Z(0)}" stroke="#888"/><text x="{X(sec_w)+6}" y="{Z(0)+4}" font-size="10">Z0 spoilboard</text>')
o.append(f'<text x="{X(cuts[1])}" y="{Z(SZ)-8}" text-anchor="middle" font-size="10">2 mm x 45deg chamfer each edge</text>')
o.append('</svg>')
open(os.path.join(d, "layout.svg"), "w").write("\n".join(o))

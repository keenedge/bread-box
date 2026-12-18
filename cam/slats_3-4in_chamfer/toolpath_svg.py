"""Write toolpaths.svg: the real tool-centre paths from the NC files, 1:1 in mm, for import into VCarve.
Origin = lower-left of the blank (SVG Y is flipped so it imports with Y up). Layers: Stock, T6_VBIT_loop,
T5_COMPRESSION_centreline, Slat_edges (reference), Slot_outlines_closed (for a VCarve Chamfer toolpath: both sides of each slot)."""
import os, re
d = os.path.dirname(os.path.abspath(__file__)); IN = 25.4
SX, SY = 19 * IN, 5.875 * IN
def cuts(fn):
    x = y = None; out = []
    for ln in open(os.path.join(d, fn)):
        if ln.startswith("("): continue
        v = {k: float(n) * IN for k, n in re.findall(r"([XYZ])(-?[\d.]+)", ln)}
        nx, ny = v.get("X", x), v.get("Y", y)
        if ln.startswith("G1") and (nx, ny) != (x, y): out.append((x, y, nx, ny))
        x, y = nx, ny
    return sorted({(min(a, c), b, max(a, c), e) for a, b, c, e in out})   # unique XY paths (depth passes overlap)
Y = lambda y: SY - y
def layer(name, col, paths):
    s = [f'<g id="{name}" inkscape:groupmode="layer" inkscape:label="{name}" fill="none" stroke="{col}" stroke-width="0.2">']
    s += [f'<path d="M {a:.4f} {Y(b):.4f} L {c:.4f} {Y(e):.4f}"/>' for a, b, c, e in paths]
    return s + ["</g>"]
V = cuts("1_of_2_T6_VBIT.nc"); E = cuts("2_of_2_T5_COMPRESSION.nc")
R = 0.125 * IN
edges = [(V[0][0], y + s * R, V[0][2], y + s * R) for _, y, _, _ in E for s in (-1, 1)]
o = ['<?xml version="1.0" encoding="UTF-8"?>',
     f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
     f'width="{SX:.3f}mm" height="{SY:.3f}mm" viewBox="0 0 {SX:.3f} {SY:.3f}">',
     f'<g id="Stock" inkscape:groupmode="layer" inkscape:label="Stock" fill="none" stroke="black" stroke-width="0.2">'
     f'<rect x="0" y="0" width="{SX:.3f}" height="{SY:.3f}"/></g>']
def slot(a, y, c):   # closed 1/4in slot outline (stadium), the slat edges that get chamfered
    t, b = Y(y + R), Y(y - R)
    return f'<path d="M {a:.4f} {t:.4f} L {c:.4f} {t:.4f} A {R:.4f} {R:.4f} 0 0 1 {c:.4f} {b:.4f} L {a:.4f} {b:.4f} A {R:.4f} {R:.4f} 0 0 1 {a:.4f} {t:.4f} Z"/>'
o += ['<g id="Slot_outlines_closed" inkscape:groupmode="layer" inkscape:label="Slot_outlines_closed" fill="none" stroke="#008000" stroke-width="0.2">'] + [slot(a, y, c) for a, y, c, _ in E] + ["</g>"]
VOFF = min(abs(b - e) for _, b, _, _ in V for _, e, _, _ in E)   # T6 loop offset from the slot centreline
def loop(a, y, c, r):   # closed stadium of radius r round the slot centreline (the T6 tool-centre loop)
    t, b = Y(y + r), Y(y - r)
    return f'<path d="M {a:.4f} {b:.4f} L {c:.4f} {b:.4f} A {r:.4f} {r:.4f} 0 0 0 {c:.4f} {t:.4f} L {a:.4f} {t:.4f} A {r:.4f} {r:.4f} 0 0 0 {a:.4f} {b:.4f} Z"/>'
o += ['<g id="T6_VBIT_loop" inkscape:groupmode="layer" inkscape:label="T6_VBIT_loop" fill="none" stroke="#e08000" stroke-width="0.2">'] + [loop(a, y, c, VOFF) for a, y, c, _ in E] + ["</g>"]
o += layer("T5_COMPRESSION_centreline", "#0000ff", E) + layer("Slat_edges_reference", "#999999", edges)
o.append("</svg>")
open(os.path.join(d, "toolpaths.svg"), "w").write("\n".join(o) + "\n")
print(len(V), len(E), V[0], E[0])

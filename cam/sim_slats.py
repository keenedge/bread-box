# CAM simulation of the slat blank G-code (V chamfer + CNC split), as a Z-map.
#   python sim_slats.py [60|90]        (default 60; plain Python 3 with numpy, scipy, matplotlib, Pillow)
#
# Blank 430 x 146 x 7.0 mm, Z0 = spoilboard, X0 Y0 = lower-left corner (as in the file headers).
# Runs file 1 (V-bit, 1/2 in, cone tip at the given Z: 60 = T7 60 deg, 90 = T6 90 deg) then file 2
# (T5 1/4 in compression, flat bottom) with sim_nc.py's sweeps on a GRID mm heightmap.
# Writes cam\slats_<A>v\sim\:
#   P4_SlatBlank_<A>V.stl          remaining stock after both files (closed mesh, mm)
#   P4_SlatBlank_<A>V_top.png, _iso.png, _section.png  and  sim_report.md (measured slat sizes)
#   P4_SlatBlank_<A>V_cuts_section.svg  cross-section after cut 1 and after cut 2 (vector)

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim_nc  # noqa: E402

GRID = 0.1
sim_nc.GRID = GRID
L, W, T = 430.0, 146.0, 7.0
V_R = 6.35          # 1/2 in V-bit: cutting radius
FLAT_R = 6.35 / 2   # T5 1/4 in compression
VARIANTS = {   # angle: (V-bit tool number, file 1, file 2)
    90: (6, "P4_SlatBlank_90V_Chamfer_CNCSplit_1_of_2_T6_VBIT.nc",
         "P4_SlatBlank_90V_Chamfer_CNCSplit_2_of_2_T5_COMPRESSION.nc"),
    60: (7, "P4_SlatBlank_60V_Chamfer_CNCSplit_1_of_2_T7_VBIT60.nc",
         "P4_SlatBlank_60V_Chamfer_CNCSplit_2_of_2_T5_COMPRESSION.nc"),
}
ANGLE = 60
VTOOL = 7


def vbit(zm, a, b):
    """ANGLE deg cone (tip at Z) swept along a level or plunging straight move."""
    k = math.tan(math.radians(ANGLE / 2.0))
    if min(a[2], b[2]) >= zm.T:
        return
    if abs(a[2] - b[2]) > 1e-9 and math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-9:
        n = max(2, int(math.ceil(np.linalg.norm(b - a) / 0.05)))
        for t in np.linspace(0, 1, n + 1):
            p = a + (b - a) * t
            vbit(zm, p, p)
        return
    i0, i1, j0, j1 = zm._window(min(a[0], b[0]) - V_R, max(a[0], b[0]) + V_R,
                                min(a[1], b[1]) - V_R, max(a[1], b[1]) + V_R)
    X, Y = np.meshgrid(zm.xs[i0:i1], zm.ys[j0:j1])
    dx, dy = b[0] - a[0], b[1] - a[1]
    A = dx * dx + dy * dy
    t = np.zeros_like(X) if A < 1e-12 else np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / A, 0, 1)
    d = np.hypot(X - (a[0] + t * dx), Y - (a[1] + t * dy))
    z = np.where(d <= V_R, min(a[2], b[2]) + d / k, np.inf)
    sub = zm.h[j0:j1, i0:i1]
    np.minimum(sub, z.astype(np.float32), out=sub)


def run(zm, path):
    import tempfile
    # MSG lines are operator text ("MSG T7 VBIT60 ..."): drop them so their words are not read as T/G codes
    with tempfile.NamedTemporaryFile("w", suffix=".nc", delete=False) as tmp:
        tmp.writelines(ln for ln in open(path) if not ln.lstrip().upper().startswith("MSG"))
    moves = sim_nc.parse(tmp.name)
    os.unlink(tmp.name)
    n = 0
    for tool, mode, a, b, arc in moves:
        if mode in ("G2", "G3"):
            raise SystemExit("arcs not expected in %s" % path)
        if tool is None and min(a[2], b[2]) >= T:
            continue                    # retract before the tool change
        if tool == VTOOL:
            vbit(zm, a, b)
        elif tool == 5:
            zm.flat(a, b, r=FLAT_R)
        else:
            raise SystemExit("unknown tool T%s in %s" % (tool, path))
        n += 1
    return n


def section(h, x, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    i = int(x / GRID)
    ys = (np.arange(h.shape[0]) + 0.5) * GRID
    z = np.clip(h[:, i], 0, None)
    fig, axs = plt.subplots(2, 1, figsize=(14, 6), dpi=130, gridspec_kw={"height_ratios": [1, 1.3]})
    for ax, (y0, y1) in zip(axs, [(0, W), (0, 40)]):
        ax.fill_between(ys, 0, z, step="mid", color="#deb887", edgecolor="#8a6d3b")
        ax.axhline(0, color="#4a6fa5", lw=2)
        ax.set_xlim(y0, y1)
        ax.set_ylim(-0.5, T + 1)
        ax.set_aspect("equal")
        ax.set_xlabel("Y mm")
        ax.set_ylabel("Z mm")
        ax.grid(alpha=0.3)
    axs[0].set_title("Cross-section at X = %.0f mm after both files (blue = spoilboard)" % x, fontsize=10)
    axs[1].set_title("Zoom: Y 0 to 40 (edge strip, slat 1, part of slat 2)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def profile_polys(z):
    """Solid runs of a heightmap column as [(y, z)] outlines (cell centres, walls at cell edges)."""
    polys = []
    n = len(z)
    j = 0
    while j < n:
        if z[j] <= 0.01:
            j += 1
            continue
        k = j
        while k < n and z[k] > 0.01:
            k += 1
        pts = [(j * GRID, 0.0), (j * GRID, float(z[j]))]
        pts += [((i + 0.5) * GRID, float(z[i])) for i in range(j, k)]
        pts += [(k * GRID, float(z[k - 1])), (k * GRID, 0.0)]
        out = [pts[0]]
        for a, b in zip(pts[1:-1], pts[2:]):        # drop points on a straight line
            o = out[-1]
            if abs((a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])) > 1e-4:
                out.append(a)
        out.append(pts[-1])
        polys.append(out)
        j = k
    return polys


def section_svg(h1, h, x, path):
    """Cross-sections at X = x after cut 1 (V-bit) and cut 2 (compression), full width and zoomed."""
    i = int(x / GRID)
    cols = [np.clip(h1[:, i], 0, None), np.clip(h[:, i], 0, None)]
    titles = ["Cut 1: T%d %d deg V-bit (file 1 of 2)" % (VTOOL, ANGLE),
              "Cut 2: T5 1/4 in compression through (file 2 of 2) = finished slats"]
    s_full, s_zoom, zoom = 6.0, 30.0, (0.0, 30.6)
    pad, gap = 30, 70
    full_w = W * s_full
    zoom_w = (zoom[1] - zoom[0]) * s_zoom
    width = int(max(full_w, zoom_w) + 2 * pad)
    blocks = []
    y = 40
    for k, (z, t) in enumerate(zip(cols, titles)):
        blocks.append((y, z, t, s_full, (0.0, W)))
        y += (T + 1) * s_full + 50
        blocks.append((y, z, t + " (zoom Y 0 to 30.6)", s_zoom, zoom))
        y += (T + 1) * s_zoom + gap
    height = int(y + 10)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
           'font-family="Arial" font-size="12">' % (width, height, width, height),
           '<rect width="100%" height="100%" fill="white"/>',
           '<text x="%d" y="20" font-size="14" font-weight="bold">P4 slat blank %d deg: simulated cross-section '
           'at X = %.0f mm (430 x 146 x 7 blank, Z0 = spoilboard)</text>' % (pad, ANGLE, x)]
    for top, z, t, sc, (y0, y1) in blocks:
        base = top + 18 + T * sc
        svg.append('<text x="%d" y="%g">%s</text>' % (pad, top + 10, t))
        svg.append('<g clip-path="none">')
        svg.append('<rect x="%d" y="%g" width="%g" height="%g" fill="none" stroke="#bbb" stroke-dasharray="3,3"/>'
                   % (pad, base - T * sc, (y1 - y0) * sc, T * sc))
        lo, hi = int(y0 / GRID), int(math.ceil(y1 / GRID))
        for poly in profile_polys(z[lo:hi]):
            pts = " ".join("%.2f,%.2f" % (pad + (py + lo * GRID - y0) * sc, base - pz * sc) for py, pz in poly)
            svg.append('<polygon points="%s" fill="#deb887" stroke="#8a6d3b" stroke-width="1"/>' % pts)
        svg.append('<line x1="%d" y1="%g" x2="%g" y2="%g" stroke="#4a6fa5" stroke-width="2"/>'
                   % (pad, base, pad + (y1 - y0) * sc, base))
        step = 10 if sc < 10 else 2
        for v in np.arange(math.ceil(y0 / step) * step, y1 + 1e-6, step):
            px = pad + (v - y0) * sc
            svg.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#333"/>' % (px, base, px, base + 5))
            svg.append('<text x="%g" y="%g" text-anchor="middle" font-size="10">%g</text>' % (px, base + 17, v))
        svg.append('</g>')
    svg.append('<text x="%d" y="%d" font-size="11" fill="#555">Tan = remaining wood, blue = spoilboard, '
               'dashed = 7 mm blank outline. Scale ticks in mm along Y.</text>' % (pad, height - 8))
    svg.append('</svg>')
    open(path, "w").write("\n".join(svg) + "\n")


def measure(h, x):
    """Pieces across Y at column x: [(y0, y1, top_y0, top_y1)] bottom extent and full-height extent."""
    i = int(x / GRID)
    z = h[:, i]
    solid = z > 0.01
    full = z > T - 0.01
    out = []
    j = 0
    n = len(z)
    while j < n:
        if not solid[j]:
            j += 1
            continue
        k = j
        while k < n and solid[k]:
            k += 1
        tops = np.flatnonzero(full[j:k])
        t0, t1 = (j + tops[0], j + tops[-1] + 1) if tops.size else (None, None)
        out.append((j * GRID, k * GRID, t0 and t0 * GRID, t1 and t1 * GRID,
                    float(z[j]), float(z[k - 1])))
        j = k
    return out


def main():
    global ANGLE, VTOOL, DIR, OUT, NAME, FILES
    ANGLE = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    VTOOL, f1, f2 = VARIANTS[ANGLE]
    FILES = [f1, f2]
    DIR = os.path.join(HERE, "slats_%dv" % ANGLE)
    OUT = os.path.join(DIR, "sim")
    NAME = "P4_SlatBlank_%dV" % ANGLE
    os.makedirs(OUT, exist_ok=True)
    zm = sim_nc.ZMap(L, W, T)
    n1 = run(zm, os.path.join(DIR, FILES[0]))
    h1 = zm.h.copy()
    n2 = run(zm, os.path.join(DIR, FILES[1]))
    h = zm.h
    t2 = sim_nc.stl_mesh(h, GRID, os.path.join(OUT, NAME + ".stl"))
    sim_nc.pictures(NAME, h, T, os.path.join(OUT, NAME + "_top.png"), os.path.join(OUT, NAME + "_iso.png"))
    section(h, L / 2, os.path.join(OUT, NAME + "_section.png"))
    section_svg(h1, h, L / 2, os.path.join(OUT, NAME + "_cuts_section.svg"))

    pieces = measure(h, L / 2)
    lines = ["# P4 slat blank, %d deg V chamfer + CNC split: simulation" % ANGLE, "",
             "Blank %g x %g x %g mm, grid %.2f mm. File 1: %d moves (T%d %d deg V-bit). "
             "File 2: %d moves (T5 1/4 in compression)." % (L, W, T, GRID, n1, VTOOL, ANGLE, n2), "",
             "Lowest Z after file 1: %.3f mm. After file 2: %.3f mm (below 0 = into the spoilboard)."
             % (float(h1.min()), float(h.min())), "",
             "## Pieces across Y at X = %.0f mm" % (L / 2), "",
             "| # | bottom Y | bottom width | top (full 7 mm) width | chamfer each side (Y) | chamfer starts at Z |",
             "|---|---|---|---|---|---|"]
    for k, (y0, y1, a, b, za, zb) in enumerate(pieces, 1):
        if a is None:
            lines.append("| %d | %.1f to %.1f | %.2f | none (max Z %.2f) | |" % (k, y0, y1, y1 - y0, max(za, zb)))
        else:
            lines.append("| %d | %.1f to %.1f | %.2f | %.2f | %.2f / %.2f | %.2f / %.2f |"
                         % (k, y0, y1, y1 - y0, b - a, a - y0, y1 - b, za, zb))
    # the bridges that hold the slats at each end
    cut = h <= 0.0
    cols = np.flatnonzero(cut.any(axis=0))
    xa, xb = cols[0] * GRID, (cols[-1] + 1) * GRID
    lines += ["", "Through-cut runs from X %.1f to %.1f: slats stay joined by %.1f mm at the left end "
              "and %.1f mm at the right end." % (xa, xb, xa, L - xb), "",
              "STL triangles: %d." % t2]
    open(os.path.join(OUT, "sim_report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

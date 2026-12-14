# CAM simulation of the 90 deg slat blank G-code (cam\slats_90v\*.nc), as a Z-map.
#   python sim_slats_90v.py            (plain Python 3 with numpy, scipy, matplotlib, Pillow)
#
# Blank 430 x 146 x 7.0 mm, Z0 = spoilboard, X0 Y0 = lower-left corner (as in the file headers).
# Runs file 1 (T6 90 deg V-bit, 1/2 in, cone tip at the given Z) then file 2 (T5 1/4 in compression,
# flat bottom) with sim_nc.py's sweeps on a GRID mm heightmap. Writes cam\slats_90v\sim\:
#   P4_SlatBlank_90V.stl           remaining stock after both files (closed mesh, mm)
#   P4_SlatBlank_90V_top.png, _iso.png, _section.png  and  sim_report.md (measured slat sizes)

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
DIR = os.path.join(HERE, "slats_90v")
OUT = os.path.join(DIR, "sim")
FILES = ["P4_SlatBlank_90V_Chamfer_CNCSplit_1_of_2_T6_VBIT.nc",
         "P4_SlatBlank_90V_Chamfer_CNCSplit_2_of_2_T5_COMPRESSION.nc"]
V_R = 6.35          # T6 1/2 in 90 deg V-bit: cutting radius
FLAT_R = 6.35 / 2   # T5 1/4 in compression
NAME = "P4_SlatBlank_90V"


def vbit90(zm, a, b):
    """90 deg cone (tip at Z) swept along a level or plunging straight move."""
    k = math.tan(math.radians(45.0))
    if min(a[2], b[2]) >= zm.T:
        return
    if abs(a[2] - b[2]) > 1e-9 and math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-9:
        n = max(2, int(math.ceil(np.linalg.norm(b - a) / 0.05)))
        for t in np.linspace(0, 1, n + 1):
            p = a + (b - a) * t
            vbit90(zm, p, p)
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
    n = 0
    for tool, mode, a, b, arc in sim_nc.parse(path):
        if mode in ("G2", "G3"):
            raise SystemExit("arcs not expected in %s" % path)
        if tool is None and min(a[2], b[2]) >= T:
            continue                    # retract before the tool change
        if tool == 6:
            vbit90(zm, a, b)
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
    os.makedirs(OUT, exist_ok=True)
    zm = sim_nc.ZMap(L, W, T)
    n1 = run(zm, os.path.join(DIR, FILES[0]))
    h1 = zm.h.copy()
    n2 = run(zm, os.path.join(DIR, FILES[1]))
    h = zm.h
    t2 = sim_nc.stl_mesh(h, GRID, os.path.join(OUT, NAME + ".stl"))
    sim_nc.pictures(NAME, h, T, os.path.join(OUT, NAME + "_top.png"), os.path.join(OUT, NAME + "_iso.png"))
    section(h, L / 2, os.path.join(OUT, NAME + "_section.png"))

    pieces = measure(h, L / 2)
    lines = ["# P4 slat blank, 90 deg V chamfer + CNC split: simulation", "",
             "Blank %g x %g x %g mm, grid %.2f mm. File 1: %d moves (T6 90 deg V-bit). "
             "File 2: %d moves (T5 1/4 in compression)." % (L, W, T, GRID, n1, n2), "",
             "Lowest Z after file 1: %.3f mm. After file 2: %.3f mm (below 0 = into the spoilboard)."
             % (float(h1.min()), float(h.min())), "",
             "## Pieces across Y at X = %.0f mm" % (L / 2), "",
             "| # | bottom Y | bottom width | top (full 7 mm) width | chamfer each side (Y) |",
             "|---|---|---|---|---|"]
    for k, (y0, y1, a, b, za, zb) in enumerate(pieces, 1):
        if a is None:
            lines.append("| %d | %.1f to %.1f | %.2f | none (max Z %.2f) | |" % (k, y0, y1, y1 - y0, max(za, zb)))
        else:
            lines.append("| %d | %.1f to %.1f | %.2f | %.2f | %.2f / %.2f |"
                         % (k, y0, y1, y1 - y0, b - a, a - y0, y1 - b))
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

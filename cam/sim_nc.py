# CAM simulation of the POSTED G-code (cam\param_v2\per_op\*.nc, what the Masso runs), as a Z-map.
#   python sim_nc.py [job ...]        (plain Python 3 with numpy, scipy, matplotlib, Pillow)
# Needs cam\param_v2\sim\ref\ from sim_export_parts.py (blank sizes and the nested parts as STL).
#
# Per job: start from the blank (Z0 = spoilboard, X0 Y0 = front-left), run the job's files in their
# NN order and sweep the tool along every G0/G1/G2/G3 move (arcs as chords of at most 0.005 mm sag):
#   T2 1/4 in flat endmill: exact swept bottom of a cylinder along each straight move;
#   T3 30 deg V-bit: a cone (tip radius 0) up to 1/4 in, exact for level moves, stamped for others.
# All tools are vertical, so a heightmap is exact for what a 3-axis router leaves (no undercuts).
# Grid GRID mm (cell centres). Then compares with the parts:
#   gouge: remaining stock below the part surface by more than GOUGE_TOL;
#   uncut: remaining stock above the part surface by more than UNCUT_TOL (inside corners R3.175
#          are expected: small blobs at inside corners are reported apart);
#   tabs:  material left in the cutter channel round each part (what holds it in the blank).
# Writes cam\param_v2\sim\<job>.stl (remaining stock, closed surface mesh), <job>_top.png,
# <job>_iso.png and sim_report.md.

import glob
import json
import math
import os
import re
import struct
import sys
import time

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
PER_OP = os.path.join(HERE, "param_v2", "per_op")
SIM = os.path.join(HERE, "param_v2", "sim")
REF = os.path.join(SIM, "ref")
IN = 25.4
GRID = 0.2              # mm per cell
STL_GRID = 0.4          # mm per cell in the STL (max of 2 x 2 sim cells: thin walls and tabs stay)
R = 6.35 / 2
V_ANGLE = 30.0
GOUGE_TOL = 0.05
UNCUT_TOL = 0.1
CORNER_AREA = 4.0       # mm^2: an uncut blob this small, at a wall, counts as an inside-corner radius
JOBS = ["J12_BoxSides", "J12_BoxBackTop", "J12_Shelf", "J12_Drawer", "J12_SlicingBoard", "J6_DrawerBottom",
        "J7_SlatStrips", "J7_SlatMat"]
WORD = re.compile(r"([A-Z])(-?\d+(?:\.\d*)?)")


# ------------------------------------------------------------------ G-code
def parse(path):
    """[(tool, mode, start, end, arc_centre or None)] in mm."""
    pos = np.array([0.0, 0.0, 50.0])
    mode, tool = "G0", None
    out = []
    for raw in open(path):
        ln = raw.strip()
        if not ln or ln.startswith("("):
            continue
        w = WORD.findall(ln)
        for k, v in w:
            if k == "G" and int(float(v)) in (0, 1, 2, 3):
                mode = "G%d" % int(float(v))
            if k == "T":
                tool = int(float(v))
        d = {k: float(v) * IN for k, v in w if k in "XYZIJ"}
        if not any(k in d for k in "XYZ"):
            continue
        end = np.array([d.get("X", pos[0]), d.get("Y", pos[1]), d.get("Z", pos[2])])
        arc = (pos[0] + d.get("I", 0.0), pos[1] + d.get("J", 0.0)) if mode in ("G2", "G3") else None
        out.append((tool, mode, pos.copy(), end, arc))
        pos = end
    return out


def chords(a, b, centre, cw):
    """Arc from a to b about centre (helical in Z) as points, sag at most 0.005 mm."""
    cx, cy = centre
    r = math.hypot(a[0] - cx, a[1] - cy)
    a0 = math.atan2(a[1] - cy, a[0] - cx)
    a1 = math.atan2(b[1] - cy, b[0] - cx)
    da = (a1 - a0) % (2 * math.pi)
    if cw:
        da -= 2 * math.pi
    if abs(da) < 1e-9:
        da = -2 * math.pi if cw else 2 * math.pi
    step = 2 * math.acos(max(-1.0, 1 - 0.005 / max(r, 1e-6))) if r > 0.005 else math.pi / 2
    n = max(2, int(math.ceil(abs(da) / max(step, 1e-3))))
    t = np.linspace(0, 1, n + 1)
    ang = a0 + da * t
    return np.stack([cx + r * np.cos(ang), cy + r * np.sin(ang), a[2] + (b[2] - a[2]) * t], axis=1)


# ------------------------------------------------------------------ tool sweep
class ZMap:
    def __init__(self, L, W, T):
        self.nx, self.ny = int(round(L / GRID)), int(round(W / GRID))
        self.h = np.full((self.ny, self.nx), T, dtype=np.float32)
        self.T = T
        self.xs = (np.arange(self.nx) + 0.5) * GRID
        self.ys = (np.arange(self.ny) + 0.5) * GRID

    def _window(self, x0, x1, y0, y1):
        i0 = max(0, int(math.floor(x0 / GRID - 0.5)))
        i1 = min(self.nx, int(math.ceil(x1 / GRID + 0.5)) + 1)
        j0 = max(0, int(math.floor(y0 / GRID - 0.5)))
        j1 = min(self.ny, int(math.ceil(y1 / GRID + 0.5)) + 1)
        return i0, i1, j0, j1

    def flat(self, a, b, r=R):
        """Cylinder of radius r swept from a to b: lowest bottom over each cell."""
        if min(a[2], b[2]) >= self.T:
            return
        i0, i1, j0, j1 = self._window(min(a[0], b[0]) - r, max(a[0], b[0]) + r, min(a[1], b[1]) - r, max(a[1], b[1]) + r)
        if i0 >= i1 or j0 >= j1:
            return
        X, Y = np.meshgrid(self.xs[i0:i1], self.ys[j0:j1])
        dx, dy = b[0] - a[0], b[1] - a[1]
        qx, qy = X - a[0], Y - a[1]
        A = dx * dx + dy * dy
        C = qx * qx + qy * qy - r * r
        if A < 1e-12:                       # plunge or retract
            z = np.where(C <= 0, min(a[2], b[2]), np.inf)
        else:
            B = -2 * (dx * qx + dy * qy)
            disc = B * B - 4 * A * C
            ok = disc >= 0
            s = np.sqrt(np.where(ok, disc, 0))
            t0 = np.clip((-B - s) / (2 * A), 0, 1)
            t1 = np.clip((-B + s) / (2 * A), 0, 1)
            # covered on [t0, t1] only if the clipped interval still lies in the disc
            ok &= ((-B - s) / (2 * A) <= 1) & ((-B + s) / (2 * A) >= 0)
            za = a[2] + (b[2] - a[2]) * t0
            zb = a[2] + (b[2] - a[2]) * t1
            z = np.where(ok, np.minimum(za, zb), np.inf)
        sub = self.h[j0:j1, i0:i1]
        np.minimum(sub, z.astype(np.float32), out=sub)

    def vbit(self, a, b):
        """30 deg V-bit (cone, tip at the given Z) swept from a to b."""
        k = math.tan(math.radians(V_ANGLE / 2))
        if min(a[2], b[2]) >= self.T:
            return
        if abs(a[2] - b[2]) < 1e-9 or math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-9:
            i0, i1, j0, j1 = self._window(min(a[0], b[0]) - R, max(a[0], b[0]) + R, min(a[1], b[1]) - R, max(a[1], b[1]) + R)
            X, Y = np.meshgrid(self.xs[i0:i1], self.ys[j0:j1])
            dx, dy = b[0] - a[0], b[1] - a[1]
            A = dx * dx + dy * dy
            if A < 1e-12:
                t = np.zeros_like(X)
            else:
                t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / A, 0, 1)
            d = np.hypot(X - (a[0] + t * dx), Y - (a[1] + t * dy))
            zt = min(a[2], b[2])
            z = np.where(d <= R, zt + d / k, np.inf)
            sub = self.h[j0:j1, i0:i1]
            np.minimum(sub, z.astype(np.float32), out=sub)
            return
        n = max(2, int(math.ceil(np.linalg.norm(b - a) / 0.05)))
        for t in np.linspace(0, 1, n + 1):
            p = a + (b - a) * t
            self.vbit(p, p)

    def move(self, tool, a, b):
        if np.linalg.norm(b[:2] - a[:2]) > 20.0:      # keep the windows small on long diagonals
            n = int(math.ceil(np.linalg.norm(b[:2] - a[:2]) / 20.0))
            pts = [a + (b - a) * (k / n) for k in range(n + 1)]
        else:
            pts = [a, b]
        for p, q in zip(pts[:-1], pts[1:]):
            (self.vbit if tool == 3 else self.flat)(p, q)


def run_file(zm, path):
    moves = parse(path)
    n = 0
    for tool, mode, a, b, arc in moves:
        if mode in ("G2", "G3"):
            pts = chords(a, b, arc, mode == "G2")
            for p, q in zip(pts[:-1], pts[1:]):
                zm.move(tool, p, q)
                n += 1
        else:
            zm.move(tool, a, b)
            n += 1
    return n, sorted(set(t for t, *_ in moves if t is not None))


# ------------------------------------------------------------------ reference
def read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    rec = np.frombuffer(data[84:84 + 50 * n], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return rec["v"].reshape(n, 3, 3).astype(np.float64)


def raster_top(zm, tris):
    """Highest surface of a solid's mesh over each cell (-inf where the part is not)."""
    top = np.full(zm.h.shape, -np.inf)
    for t in tris:
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = t
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue                      # vertical face
        i0, i1, j0, j1 = zm._window(min(x0, x1, x2), max(x0, x1, x2), min(y0, y1, y2), max(y0, y1, y2))
        X, Y = np.meshgrid(zm.xs[i0:i1], zm.ys[j0:j1])
        l0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
        l1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
        l2 = 1 - l0 - l1
        inside = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        z = np.where(inside, l0 * z0 + l1 * z1 + l2 * z2, -np.inf)
        sub = top[j0:j1, i0:i1]
        np.maximum(sub, z, out=sub)
    return top


# ------------------------------------------------------------------ STL out
def stl_mesh(h, cell, path):
    """Closed surface of the remaining stock from heightmap h (cells of size cell, material 0..h):
    tops and bottoms merged into rectangles of equal height, walls merged along runs. Rectangles
    share edges with T-junctions (not vertex-matched), which viewers and slicers accept."""
    q = np.round(np.clip(h, 0, None) / 0.01).astype(np.int32)        # 0.01 mm steps; 0 = no material
    ny, nx = q.shape
    tris = []

    def quad(p0, p1, p2, p3):
        tris.append((p0, p1, p2))
        tris.append((p0, p2, p3))

    # tops and bottoms: runs along X per row, merged down the rows when identical
    open_runs = {}
    rects = []
    for j in range(ny):
        row = q[j]
        cuts = np.flatnonzero(np.diff(row)) + 1
        starts = np.concatenate([[0], cuts])
        ends = np.concatenate([cuts, [nx]])
        now = {}
        for s, e in zip(starts, ends):
            v = int(row[s])
            if v == 0:
                continue
            key = (int(s), int(e), v)
            now[key] = open_runs.pop(key, j)
        for (s, e, v), j0 in open_runs.items():
            rects.append((s, e, j0, j, v))
        open_runs = now
    for (s, e, v), j0 in open_runs.items():
        rects.append((s, e, j0, ny, v))
    for s, e, j0, j1, v in rects:
        x0, x1, y0, y1, z = s * cell, e * cell, j0 * cell, j1 * cell, v * 0.01
        quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))          # top, normal +Z
        quad((x0, y0, 0), (x0, y1, 0), (x1, y1, 0), (x1, y0, 0))          # bottom, normal -Z
    # walls between X neighbours (and the outside): boundary at x = i * cell between columns i-1, i
    pad = np.pad(q, ((0, 0), (1, 1)))
    left, right = pad[:, :-1], pad[:, 1:]                   # value left and right of each x boundary
    diff = left != right
    for i in range(nx + 1):
        col = np.flatnonzero(diff[:, i])
        if col.size == 0:
            continue
        lv, rv = left[col, i], right[col, i]
        brk = np.flatnonzero((np.diff(col) != 1) | (np.diff(lv) != 0) | (np.diff(rv) != 0)) + 1
        for g in np.split(np.arange(col.size), brk):
            j0, j1 = col[g[0]], col[g[-1]] + 1
            a, b = int(lv[g[0]]), int(rv[g[0]])
            x, y0, y1 = i * cell, j0 * cell, j1 * cell
            za, zb = min(a, b) * 0.01, max(a, b) * 0.01
            if a > b:      # material on the left: wall faces +X
                quad((x, y0, za), (x, y1, za), (x, y1, zb), (x, y0, zb))
            else:          # faces -X
                quad((x, y0, za), (x, y0, zb), (x, y1, zb), (x, y1, za))
    pad = np.pad(q, ((1, 1), (0, 0)))
    lo, hi = pad[:-1, :], pad[1:, :]                        # below and above each y boundary
    diff = lo != hi
    for j in range(ny + 1):
        row = np.flatnonzero(diff[j])
        if row.size == 0:
            continue
        lv, hv = lo[j, row], hi[j, row]
        brk = np.flatnonzero((np.diff(row) != 1) | (np.diff(lv) != 0) | (np.diff(hv) != 0)) + 1
        for g in np.split(np.arange(row.size), brk):
            i0, i1 = row[g[0]], row[g[-1]] + 1
            a, b = int(lv[g[0]]), int(hv[g[0]])
            y, x0, x1 = j * cell, i0 * cell, i1 * cell
            za, zb = min(a, b) * 0.01, max(a, b) * 0.01
            if a > b:      # material below (smaller y): wall faces +Y
                quad((x0, y, za), (x0, y, zb), (x1, y, zb), (x1, y, za))
            else:
                quad((x0, y, za), (x1, y, za), (x1, y, zb), (x0, y, zb))
    v = np.array(tris, dtype=np.float32)
    nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = (nrm / np.where(ln == 0, 1, ln)).astype(np.float32)
    rec = np.zeros(len(v), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    rec["n"] = nrm
    rec["v"] = v.reshape(-1, 9)
    with open(path, "wb") as f:
        f.write(b"bread box CAM sim: remaining stock, mm".ljust(80, b" "))
        f.write(struct.pack("<I", len(v)))
        f.write(rec.tobytes())
    return len(v)


# ------------------------------------------------------------------ pictures
def pictures(job, h, T, top_path, iso_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LightSource
    ny, nx = h.shape
    L, W = nx * GRID, ny * GRID
    hc = np.clip(h, 0, None)
    ls = LightSource(azdeg=315, altdeg=40)
    def shade(z):
        # wood colour darkening with depth, lit from the top left; cut through = spoilboard blue
        frac = np.clip(z / T, 0, 1)[..., None]
        base = (0.55 + 0.45 * frac) * np.array([0.87, 0.72, 0.50])
        rgb = ls.shade_rgb(base, z, vert_exag=3, blend_mode="soft")
        rgb[z <= 0.0] = (0.80, 0.86, 0.94)
        return rgb
    rgb = shade(hc)
    fig = plt.figure(figsize=(max(6, 12 * L / max(L, W)), max(4, 12 * W / max(L, W)) + 0.6), dpi=130)
    ax = fig.add_axes([0.06, 0.08, 0.92, 0.84])
    ax.imshow(rgb, origin="lower", extent=(0, L, 0, W), interpolation="nearest")
    ax.set_title("%s - remaining stock after the posted G-code (top view, blue = cut through)" % job, fontsize=10)
    ax.set_xlabel("X mm")
    ax.set_ylabel("Y mm")
    fig.savefig(top_path)
    plt.close(fig)
    # isometric: surface plot of a 1 mm grid (max of the cells, so tabs and thin walls show)
    f = max(1, int(round(1.0 / GRID)))
    hy, hx = (ny // f) * f, (nx // f) * f
    hs = hc[:hy, :hx].reshape(hy // f, f, hx // f, f).max(axis=(1, 3))
    Xs, Ys = np.meshgrid(np.arange(hs.shape[1]) * GRID * f, np.arange(hs.shape[0]) * GRID * f)
    fig = plt.figure(figsize=(12, 8), dpi=120)
    ax = fig.add_subplot(111, projection="3d")
    rgb = shade(hs)
    ax.set_proj_type("ortho")
    ax.plot_surface(Xs, Ys, hs, facecolors=rgb, rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False)
    ax.set_box_aspect((L, W, max(T * 4, 0.04 * max(L, W))))
    ax.view_init(elev=35, azim=-60)
    ax.set_title("%s - remaining stock, isometric (Z exaggerated x4)" % job, fontsize=10)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    fig.savefig(iso_path, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ compare
def compare(job, zm, info):
    h = zm.h.astype(np.float64)
    design = np.full(h.shape, -np.inf)
    names = np.zeros(h.shape, dtype=np.int16)
    for k, p in enumerate(info["parts"]):
        top = raster_top(zm, read_stl(os.path.join(REF, p["stl"])))
        names[top > -np.inf] = k + 1
        design = np.maximum(design, top)
    part = design > -np.inf
    # a 3 x 3 neighbourhood absorbs the half-cell uncertainty at every wall (0.2 mm laterally)
    dmin = -ndimage.maximum_filter(np.where(part, -design, np.inf), size=3)
    dmax = ndimage.maximum_filter(design, size=3)
    core = ndimage.binary_erosion(part, iterations=1)
    vmask = np.zeros(h.shape, bool)
    vres = None
    if info.get("vlines"):
        # V-grooves are cut into the mat on purpose: check them on their own
        for x0, y0, x1, y1 in info["vlines"]:
            j = (zm.ys > y0 - 2.5) & (zm.ys < y0 + 2.5)
            vmask[j, :] = True
        vmask &= part
        rows = []
        for x0, y0, x1, y1 in info["vlines"]:
            jj = int(round(y0 / GRID - 0.5))
            band = h[max(0, jj - 15):jj + 16, :][:, core[jj]]
            prof = band.min(axis=1)
            cut = np.flatnonzero(prof < zm.T - 0.05)
            width = (cut.size * GRID) if cut.size else 0.0
            # the V tip falls between cell centres: back the nearest cell's depth out along the 15 deg flank
            off = float(np.abs(zm.ys[max(0, jj - 15):jj + 16] - y0).min())
            rows.append((y0, float(band.min()) - off / math.tan(math.radians(V_ANGLE / 2)), width))
        vres = rows
    gouge = core & ~vmask & (h < dmin - GOUGE_TOL)
    uncut = core & ~vmask & (h > dmax + UNCUT_TOL)
    res = dict(gouge_cells=int(gouge.sum()), gouge_depth=float((dmin - h)[gouge].max()) if gouge.any() else 0.0)
    lab, n = ndimage.label(uncut)
    blobs = []
    with np.errstate(invalid="ignore"):
        steep = part & (dmax - dmin > 0.5)                      # a wall of the part (outline or pocket)
    walls = ndimage.binary_dilation(~part | steep, iterations=2)
    for k, sl in enumerate(ndimage.find_objects(lab)):
        m = lab[sl] == k + 1
        area = m.sum() * GRID * GRID
        excess = float((h[sl] - dmax[sl])[m].max())
        cx = (sl[1].start + sl[1].stop) / 2 * GRID
        cy = (sl[0].start + sl[0].stop) / 2 * GRID
        pname = info["parts"][int(np.bincount(names[sl][m]).argmax()) - 1]["name"] if names[sl][m].any() else "?"
        corner = bool(area <= CORNER_AREA and walls[sl][m].any())
        blobs.append(dict(part=pname, x=round(cx, 1), y=round(cy, 1), area=round(area, 2), excess=round(excess, 2), corner=corner))
    res["uncut"] = blobs
    # tabs: material left in the cutter channel (outside the parts, within one bit diameter of them)
    dist = ndimage.distance_transform_edt(~part) * GRID
    channel = (dist > GRID * 1.5) & (dist < 2 * R - GRID)
    tabm = channel & (h > 0.05)
    lab, n = ndimage.label(tabm, structure=np.ones((3, 3)))
    tabs = []
    for k, sl in enumerate(ndimage.find_objects(lab)):
        m = lab[sl] == k + 1
        area = m.sum() * GRID * GRID
        if area < 2.0:
            continue
        ys, xs = np.nonzero(m)
        ext = max(np.ptp(xs) + 1, np.ptp(ys) + 1) * GRID
        tabs.append(dict(x=round((sl[1].start + sl[1].stop) / 2 * GRID, 1), y=round((sl[0].start + sl[0].stop) / 2 * GRID, 1),
                         length=round(ext, 1), height=round(float(h[sl][m].max()), 2), area=round(area, 1)))
    res["tabs"] = tabs
    res["through"] = float((h <= 0.0).mean())
    res["vgrooves"] = vres
    return res


# ------------------------------------------------------------------ main
def simulate(job):
    t0 = time.time()
    info = json.load(open(os.path.join(REF, job + ".json")))
    bx0, by0, bz0, bx1, by1, bz1 = info["blank"]
    zm = ZMap(bx1 - bx0, by1 - by0, bz1 - bz0)
    files = sorted(glob.glob(os.path.join(PER_OP, job + "-*.nc")))
    nseg, tools = 0, set()
    for f in files:
        n, t = run_file(zm, f)
        nseg += n
        tools |= set(t)
    t_sim = time.time() - t0
    res = compare(job, zm, info)
    os.makedirs(SIM, exist_ok=True)
    f = int(round(STL_GRID / GRID))
    ny, nx = zm.h.shape
    hs = np.clip(zm.h[:(ny // f) * f, :(nx // f) * f], 0, None).reshape(ny // f, f, nx // f, f).max(axis=(1, 3))
    ntri = stl_mesh(hs, STL_GRID, os.path.join(SIM, job + ".stl"))
    pictures(job, zm.h, zm.T, os.path.join(SIM, job + "_top.png"), os.path.join(SIM, job + "_iso.png"))
    res.update(job=job, files=len(files), segments=nseg, tools=sorted(tools), blank=[bx1 - bx0, by1 - by0, bz1 - bz0],
               t_sim=round(t_sim, 1), t_total=round(time.time() - t0, 1), stl_tris=ntri,
               stl_mb=round(os.path.getsize(os.path.join(SIM, job + ".stl")) / 1e6, 1))
    with open(os.path.join(SIM, job + "_result.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return res


def report(results):
    L = ["# CAM simulation of the posted G-code", "",
         "Generated by `cam/sim_nc.py` (Z-map, %.1f mm grid) from `cam/param_v2/per_op/*.nc`, compared with" % GRID,
         "the parts nested in each job (`sim_export_parts.py`). T2 is swept as a 1/4 in flat endmill, T3 as a",
         "30 deg V-bit; arcs as chords. Gouge = stock below the part surface by more than %.2f mm; uncut = above" % GOUGE_TOL,
         "it by more than %.1f mm. Walls are compared over a 3 x 3 cell neighbourhood (0.2 mm lateral tolerance)," % UNCUT_TOL,
         "so this checks depths and floors exactly and walls to 0.2 mm (check_nc checks walls exactly).",
         "STLs are the remaining stock at %.1f mm cells (max of the sim cells), Z0 = spoilboard." % STL_GRID, "",
         "| Job | Blank (mm) | Files | Moves | Gouges | Uncut blobs (inside corners / other) | Tabs | Sim time |",
         "|---|---|---|---|---|---|---|---|"]
    for r in results:
        corner = [b for b in r["uncut"] if b["corner"]]
        other = [b for b in r["uncut"] if not b["corner"]]
        L.append("| %s | %.0f x %.0f x %g | %d | %d | %s | %d / %d | %d | %.0f s |" % (
            r["job"], r["blank"][0], r["blank"][1], r["blank"][2], r["files"], r["segments"],
            "none" if not r["gouge_cells"] else "%d cells, %.2f mm deep" % (r["gouge_cells"], r["gouge_depth"]),
            len(corner), len(other), 0 if r.get("vgrooves") else len(r["tabs"]), r["t_total"]))
    L.append("")
    for r in results:
        L += ["## %s" % r["job"], ""]
        L.append("- Tools in the files: %s. STL: %d triangles, %.1f MB. Cut through: %.0f%% of the blank." % (
            ", ".join("T%d" % t for t in r["tools"]), r["stl_tris"], r["stl_mb"], 100 * r["through"]))
        L.append("- Gouges: %s." % ("none" if not r["gouge_cells"] else "%d cells, deepest %.2f mm" % (r["gouge_cells"], r["gouge_depth"])))
        corner = [b for b in r["uncut"] if b["corner"]]
        other = [b for b in r["uncut"] if not b["corner"]]
        if corner:
            L.append("- Inside-corner leftovers (R3.175, expected): %d, largest %.2f mm^2, up to %.2f mm high." % (
                len(corner), max(b["area"] for b in corner), max(b["excess"] for b in corner)))
        if other:
            L.append("- Other uncut material: %d blob(s):" % len(other))
            for b in sorted(other, key=lambda b: -b["area"])[:12]:
                L.append("  - %s at X %.1f Y %.1f: %.1f mm^2, %.2f mm above the part surface" % (
                    b["part"], b["x"], b["y"], b["area"], b["excess"]))
        if not r["uncut"]:
            L.append("- Uncut material: none.")
        if r.get("vgrooves") and r["tabs"]:
            L.append("- No tabs (by design). The trim stops 0.2 mm above the canvas, so a %.1f mm skin (canvas + 0.2 mm"
                     " of wood) stays all round the mat in the trim channel: cut it with a knife." % max(t["height"] for t in r["tabs"]))
        elif r["tabs"]:
            lens = [t["length"] for t in r["tabs"]]
            hts = [t["height"] for t in r["tabs"]]
            L.append("- Tabs as cut: %d, %.1f-%.1f mm long at the base (the tab's sloped ends included), %.2f-%.2f mm high." % (
                len(r["tabs"]), min(lens), max(lens), min(hts), max(hts)))
            if r["job"] == "J7_SlatStrips":
                L.append("  (16 tabs: the facing tabs of neighbouring strips meet in the shared channel and join, so"
                         " they count as 10 pieces of material: 2 + 2 x 3 joined + 2.)")
        else:
            L.append("- Tabs: none.")
        if r.get("vgrooves"):
            v = r["vgrooves"]
            L.append("- V-grooves: %d; tip at Z %.2f-%.2f mm (canvas top Z 1.0); %.1f-%.1f mm wide at the top." % (
                len(v), min(x[1] for x in v), max(x[1] for x in v), min(x[2] for x in v), max(x[2] for x in v)))
        L.append("")
    with open(os.path.join(SIM, "sim_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:] == ["--report"]:          # rewrite sim_report.md from the saved results
        report([json.load(open(os.path.join(SIM, j + "_result.json"))) for j in JOBS])
        sys.exit()
    jobs = sys.argv[1:] or JOBS
    out = []
    for j in jobs:
        r = simulate(j)
        print(j, "moves", r["segments"], "gouge", r["gouge_cells"], "uncut", len(r["uncut"]), "tabs", len(r["tabs"]),
              "%.0f s" % r["t_total"], "%.1f MB" % r["stl_mb"])
        out.append(r)
    if not sys.argv[1:]:
        report(out)

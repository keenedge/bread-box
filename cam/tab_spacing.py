# Tab spacing between neighbouring parts of a CAM job.
# A tab's footprint is the strip of the cutter path it leaves uncut: Width long along the path and one
# cutter diameter across it. Footprints of two parts must stay MIN_CLEAR apart (1 in) so each tab
# can be reached and cut free on its own.
#   used by build_cam_12mm.refresh_tabs (to stagger tabs) and check_nc.py (to report the spacing)

import FreeCAD as App
import Part
import Path
import PathScripts.PathUtils as PathUtils
from FreeCAD import Vector as V

MIN_CLEAR = 25.4
STAGGER = 38.0      # facing tabs of two parts are slid apart until this far (so they never line up)
DIA = 6.35


def tags_of(op):
    """The tags dressup in an operation's dressup chain (the operation itself, or under a ramp)."""
    o = op
    while o is not None:
        if hasattr(o, "Positions"):
            return o
        o = o.Base if isinstance(getattr(o, "Base", None), App.DocumentObject) else None
    return None


def flat_op(t):
    """The Profile operation under a tags dressup (through any ramp)."""
    f = t.Base
    while isinstance(getattr(f, "Base", None), App.DocumentObject):
        f = f.Base
    return f


def bottom_wire(op):
    """The loop the cutter runs at the final depth, flattened to Z 0."""
    path = PathUtils.getPathWithPlacement(op)
    wire, _, _ = Path.Geom.wireForPath(path)
    edges = wire.Edges
    zmin = min(min(v.Point.z for v in e.Vertexes) for e in edges)
    bottom = [e.copy() for e in edges
              if all(abs(v.Point.z - zmin) < 1e-4 for v in e.Vertexes) and e.Length > 1e-6]
    for e in bottom:
        e.translate(V(0, 0, -zmin))
    return Part.Wire(Part.__sortEdges__(bottom)) if bottom else None


def footprint(wire, p, width, dia=DIA):
    """Rectangle (Width along the path x dia across) centred on the path point nearest p."""
    pt = V(p.x, p.y, 0)
    vx = Part.Vertex(pt)
    e = min(wire.Edges, key=lambda ed: ed.distToShape(vx)[0])
    c = e.distToShape(vx)[1][0][0]
    u = e.tangentAt(e.Curve.parameter(c))
    u.z = 0
    u.normalize()
    n = V(-u.y, u.x, 0)
    a, b = u * (width / 2.0), n * (dia / 2.0)
    pts = [c - a - b, c + a - b, c + a + b, c - a + b]
    return Part.Face(Part.makePolygon(pts + [pts[0]]))


def tab_sets(job):
    """{part: (tag dressup, wire, [footprints])} for the roughing profiles of a job."""
    out = {}
    for op in job.Operations.Group:
        t = tags_of(op)
        if t is None or op.Label.endswith("_Finish"):
            continue
        part = t.Label.split("_")[3]
        w = bottom_wire(flat_op(t))
        out[part] = (t, w, [footprint(w, p, t.Width.Value) for p in t.Positions])
    return out


def min_clearance(job):
    """Smallest distance between tab footprints of two different parts: (mm, part a, part b)."""
    sets = tab_sets(job)
    best = (float("inf"), "", "")
    names = list(sets)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for fa in sets[a][2]:
                for fb in sets[b][2]:
                    d = fa.distToShape(fb)[0]
                    if d < best[0]:
                        best = (d, a, b)
    return best


def stagger(job, avoid=(), step=2.0, reach=120.0, corner=6.0, clear=MIN_CLEAR):
    """Slide tabs along their own path, part by part in job order, until every tab is MIN_CLEAR from
    the tabs of the parts already placed. Tabs move only along straight runs, at least `corner` mm
    plus half a tab from the ends of a straight run (so never onto a corner arc), stay a tab and a
    half from the part's own other tabs, and keep clear of the faces in `avoid` (pocket floors below
    the tab top). Returns [(part, tab index, moved mm)] and the list of tabs that could not be cleared."""
    sets = tab_sets(job)
    placed = []          # (part, footprint)
    moves, stuck = [], []
    for part, (t, w, _) in sets.items():
        width = t.Width.Value
        pts = w.discretize(Distance=step)
        own = []

        def ok(p, fp):
            if any(fp.distToShape(f)[0] < clear + 0.1 for q, f in placed if q != part):
                return False
            if any(fp.distToShape(f)[0] < width * 1.5 for f in own):
                return False
            if any(fp.distToShape(f)[0] < 1.0 for f in avoid):
                return False
            return True

        def on_straight(p):
            vx = Part.Vertex(p)
            e = min(w.Edges, key=lambda ed: ed.distToShape(vx)[0])
            if not isinstance(e.Curve, Part.Line):
                return False
            return min(p.distanceToPoint(e.Vertexes[0].Point), p.distanceToPoint(e.Vertexes[-1].Point)) \
                >= corner + width / 2.0

        new = []
        for k, p in enumerate(t.Positions):
            fp = footprint(w, p, width)
            if ok(p, fp):
                new.append(V(p.x, p.y, 0))
                own.append(fp)
                continue
            i0 = min(range(len(pts)), key=lambda i: (pts[i] - V(p.x, p.y, 0)).Length)
            found = None
            for j in range(1, int(reach / step) + 1):
                for sgn in (1, -1):
                    q = pts[(i0 + sgn * j) % len(pts)]
                    if not on_straight(q):
                        continue
                    f2 = footprint(w, q, width)
                    if ok(q, f2):
                        found = (q, f2, j * step)
                        break
                if found:
                    break
            if found:
                new.append(V(found[0].x, found[0].y, 0))
                own.append(found[1])
                moves.append((part, k, found[2]))
            else:
                new.append(V(p.x, p.y, 0))
                own.append(fp)
                stuck.append((part, k))
        t.Positions = new
        t.Disabled = []
        placed += [(part, f) for f in own]
    return moves, stuck

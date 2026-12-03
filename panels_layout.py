# Panel layout drawing: first how the four boards are crosscut and ripped, then each glued panel with the board strips it is made from, and the 2D
# profiles of the parts nested on it by the CAM jobs.
#
# Two steps, both rerunnable:
#   1. In FreeCAD (CAM file open or openable):  exec(open(r"D:\projects\breadbox\panels_layout.py").read())
#      -> writes panels_layout.json (part outlines, features and tabs, read from BreadBox_CAM_12mm),
#         then draws the SVG.
#   2. Without FreeCAD:  python panels_layout.py   -> redraws panels_layout.svg from the JSON.
# Board strips come from cutlist_ash_boards.py. Drawn in mm at 1:1 (prints to scale).

import json
import os

HERE = r"D:\projects\breadbox"
JSON = os.path.join(HERE, "panels_layout.json")
SVG = os.path.join(HERE, "panels_layout.svg")
CAM_FILE = os.path.join(HERE, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd")
IN = 25.4
JOBS = [("P1a", "J12_BoxSides", "Box sides"), ("P1b", "J12_BoxBackTop", "Box back, shelf and top"),
        ("P2a", "J12_Drawer", "Drawer"), ("P2b", "J12_SlicingBoard", "Slicing board"),
        ("P3", "J6_DrawerBottom", "Drawer bottom")]


# ------------------------------------------------------------------ FreeCAD export
def export():
    import FreeCAD as App
    import Part
    from FreeCAD import Vector as V
    import sys
    sys.path.insert(0, os.path.join(HERE, "cam"))
    import tab_spacing as TabSpacing
    name = os.path.basename(CAM_FILE)[:-6]
    doc = App.getDocument(name) if name in App.listDocuments() else App.openDocument(CAM_FILE, True)

    def poly(w):
        return [(round(p.x, 2), round(p.y, 2)) for p in w.discretize(Deflection=0.1)]

    out = {}
    for pid, job_label, title in JOBS:
        job = [o for o in doc.Objects if o.Name.startswith("Job") and o.TypeId.startswith("Path")
               and o.Label == job_label][0]
        bb = job.Stock.Shape.BoundBox
        T = bb.ZLength
        parts = []
        tabs = {}
        for op in job.Operations.Group:
            t = TabSpacing.tags_of(op)        # Profile -> Tags -> Ramp: the tags sit under the ramp
            if t is not None and not op.Label.endswith("_Finish"):    # finish = same tabs
                part = op.Label.split("_")[3]
                tabs[part] = [(round(p.x, 2), round(p.y, 2)) for p in t.Positions]
                tabs[part + "_w"] = t.Width.Value
        for o in doc.Objects:
            if not o.Name.startswith(job_label + "_") or o.Name.endswith("_Parts"):
                continue
            rest = o.Name[len(job_label) + 1:]
            if "_" in rest or not hasattr(o, "Shape") or not o.Shape.Solids:
                continue
            s = o.Shape
            pb = s.BoundBox
            low = s.slice(V(0, 0, 1), pb.ZMin + 0.01)
            outer = Part.Face(max(low, key=lambda w: Part.Face(w).Area))
            holes = [w for w in low if not w.isSame(outer.OuterWire)]
            slab = Part.makeBox(pb.XLength + 20, pb.YLength + 20, 0.02, V(pb.XMin - 10, pb.YMin - 10, pb.ZMax - 0.01))
            tops = [f for f in s.common(slab).Faces if abs(f.CenterOfMass.z - (pb.ZMax - 0.01)) < 1e-3]
            top = tops[0]
            for f in tops[1:]:
                top = top.fuse(f)
            top.translate(V(0, 0, (pb.ZMin + 0.01) - (pb.ZMax - 0.01)))    # onto the plane of the outline
            feats = outer.cut(top)
            fe = [[poly(w) for w in f.Wires] for f in feats.Faces if f.Area > 1.0]
            parts.append(dict(name=rest, outline=poly(outer.OuterWire), features=fe,
                              holes=[poly(w) for w in holes], bbox=[pb.XMin, pb.YMin, pb.XMax, pb.YMax],
                              tabs=tabs.get(rest, []), tab_w=tabs.get(rest + "_w", 8.0)))
        out[pid] = dict(job=job_label, title=title, blank=[bb.XLength, bb.YLength, T], parts=parts)
    with open(JSON, "w") as f:
        json.dump(out, f, indent=1)
    return out


# ------------------------------------------------------------------ drawing
def boards():
    import importlib.util
    spec = importlib.util.spec_from_file_location("cab", os.path.join(HERE, "cutlist_ash_boards.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    strips = {}
    for b, cuts in m.PLAN.items():
        for p, rips in cuts:
            for w, lab in rips:
                q = "P4" if lab.startswith("P4") else p
                if lab.startswith(q):
                    strips.setdefault(q, []).append((lab, b, w))
    for p in strips:
        strips[p].sort()
    return m, strips


def board_section(m, y_off, text):
    """The four boards (drawn 1:3), crosscut into panel pieces and ripped into strips."""
    s = 1.0 / 3.0 * IN          # drawing mm per inch
    ox = 40.0
    els = [text(ox, y_off, "1. Breaking down the boards (drawn 1:3) - crosscut first, then rip. 1 in end trim, 1/4 in straight-line "
                "rip each edge, 1/8 in kerf. Every piece is 4 in longer than its panel (2 in spare each end).", 7)]
    y = y_off + 14
    for b in "ABCD":
        Wb = m.BOARDS[b]
        els.append(text(ox, y - 3, "Board %s - %g in x 9 ft" % (b, Wb), 6))
        els.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" class="raw"/>' % (ox, y, m.BOARD_L * s, Wb * s))
        x = ox + m.END_TRIM * s
        for p, rips in m.PLAN[b]:
            L = m.cutlen(p)
            yy = y + m.STRAIGHTEN * s
            for w, lab in rips:
                key = "spare" if lab == "spare" else ("P4" if lab.startswith("P4") else p)
                els.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#444" stroke-width="0.3"/>' % (
                    x, yy, L * s, w * s, m.COL[key]))
                els.append(text(x + 2, yy + w * s / 2 + 1.5, '%s  %g x %.2f in' % (lab.replace('"', " in"), L, w), 5))
                yy += (w + m.KERF) * s
            x += (L + m.KERF) * s
        els.append(text(x + 3, y + Wb * s / 2 + 1.5, "%.0f in left over" % m.leftover(b), 4.5, "start", "small"))
        y += Wb * s + 14
    return els, y + 6


def draw(data):
    m, strips = boards()
    TRIM = m.EDGE_TRIM / 2 * IN        # per edge
    JOINT = m.JOINT * IN
    ENDT = (m.LEN_ADD / 2) * IN
    W = 1100.0
    els = []
    y_off = 40.0

    def pts(poly, ox, oy, H):
        return " ".join("%.2f,%.2f" % (ox + x, oy + H - y) for x, y in poly)

    def text(x, y, s, size=5, anchor="start", cls="lbl"):
        return '<text x="%.1f" y="%.1f" font-size="%g" text-anchor="%s" class="%s">%s</text>' % (x, y, size, anchor, cls, s)

    def arrow(x, y, L=30):
        return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="grain" marker-end="url(#ar)"/>' % (x, y, x + L, y))

    els.append(text(20, 16, "Bread box - glued panels, board strips and CNC parts (12 mm ash, 1/4 in bit)", 9))
    els.append(text(20, 27, "Panels drawn 1:1 in mm (inch values in labels). X0 Y0 = front-left corner of each blank. Grain runs along X (left-right).", 5))
    sec, y_off = board_section(m, y_off + 12, text)
    els += sec
    for pid in ("P1a", "P1b", "P2a", "P2b", "P3", "P4"):
        if pid == "P4":
            L4 = 338.0
            cut = m.cutlen("P4") * IN
            pieces = [("B", m.usable("B") * IN), ("B half", m.halves("B") * IN)]
            H = sum(w for _, w in pieces) + 20
            oy = y_off + 22
            ox = 40.0
            els.append(text(ox, oy - 10, "2. P4 Slats and tongues - two %g in pieces of board B" % m.cutlen("P4") + " planed to 12 mm, NOT glued; ripped on the table saw", 7))
            y = 0.0
            for b, w in pieces:
                yy = oy + y
                els.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" class="board"/>' % (ox, yy, cut, w))
                els.append(text(ox + cut + 4, yy + w / 2, "%s %.2fin x 15in" % (b, w / IN), 5))
                y += w + 20
            # rip lines: 20 slat strips of 9 mm, 3 tongue strips of 6 mm, kerf 3.2
            kerf = m.KERF * IN
            yy, piece, used = oy, 0, 0.0
            rips = [("slat", 9.0)] * 20 + [("tongue", 6.0)] * 3
            for i, (kind, w) in enumerate(rips):
                if used + w > pieces[piece][1]:
                    piece += 1
                    used = 0.0
                    yy = oy + pieces[0][1] + 20
                y0 = yy + used
                els.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" class="%s"/>' % (
                    ox + (cut - L4) / 2, y0, L4, w, "rip" if kind == "slat" else "rip2"))
                used += w + kerf
            els.append(arrow(ox + cut - 60, oy - 3))
            els.append(text(ox, oy + H + 12, "20 strips 338 x 9 mm (plane to 8 -> 18 slats 338 x 12 x 8 + 2 spare); "
                                              "3 strips 338 x 6 mm -> 36 tongues 20 x 8 x 6 (+6 spare). Rip lines thin.", 5))
            y_off = oy + H + 30
            continue
        d = data[pid]
        L, Wb, T = d["blank"]
        st = strips[pid]
        n = len(st)
        glued = sum(w * IN for _, _, w in st) - JOINT * (n - 1)
        rough_w = glued
        ox = 40.0 + ENDT
        title = "2. %s %s - blank %.0f x %.0f x %g mm (%.2f x %.2f x %.3f in), job %s" % (
            pid, d["title"], L, Wb, T, L / IN, Wb / IN, T / IN, d["job"])
        oy = y_off + 22
        H = rough_w
        # blank sits centred in the glued width
        by = oy + (rough_w - Wb) / 2
        els.append(text(40, oy - 10, title, 7))
        # strips (dashed), from the top of the glue-up down
        y = oy
        for k, (lab, b, w) in enumerate(st):
            ww = w * IN - (JOINT / 2 if k > 0 else 0) - (JOINT / 2 if k < n - 1 else 0)
            els.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" class="board"/>' % (ox - ENDT, y, L + 2 * ENDT, ww))
            els.append(text(ox - ENDT - 3, y + ww / 2 + 2, "%s %.2fin" % (b, w), 5, "end"))
            els.append(text(ox + L + ENDT + 3, y + ww / 2 + 2, lab, 4, "start", "small"))
            els.append(arrow(ox - ENDT + 3, y + ww / 2, 18))
            y += ww
        # blank
        els.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" class="blank"/>' % (ox, by, L, Wb))
        # origin
        els.append('<circle cx="%.1f" cy="%.1f" r="2.5" class="origin"/>' % (ox, by + Wb))
        els.append(text(ox + 3, by + Wb + 8, "X0 Y0", 5, "start", "origin"))
        for p in d["parts"]:
            els.append('<polygon points="%s" class="part"/>' % pts(p["outline"], ox, by, Wb))
            for h in p["holes"]:
                els.append('<polygon points="%s" class="feat"/>' % pts(h, ox, by, Wb))
            for f in p["features"]:
                d_ = " ".join("M" + pts(w, ox, by, Wb).replace(" ", " L") + " Z" for w in f)
                els.append('<path d="%s" class="feat" fill-rule="evenodd"/>' % d_)
            for tx, ty in p["tabs"]:
                els.append('<circle cx="%.1f" cy="%.1f" r="2" class="tab"/>' % (ox + tx, by + Wb - ty))
            x0, y0, x1, y1 = p["bbox"]
            els.append(text(ox + (x0 + x1) / 2, by + Wb - (y0 + y1) / 2 + 2, "%s  %.0f x %.0f" % (p["name"], x1 - x0, y1 - y0), 6, "middle", "plbl"))
        els.append(text(ox, by + Wb + 16, "Glued width %.0f mm (%.2f in) from %d strips; blank %.0f x %.0f mm. Cut pieces %.0f in long."
                        % (rough_w, rough_w / IN, n, L, Wb, m.cutlen(pid)), 5))
        y_off = oy + H + 30
    # legend
    lg = y_off + 10
    items = [("blank", "Panel / CNC blank outline (finished size)"),
             ("board", "Board strip (glue-up), label = board and width"),
             ("part", "Part profile as nested in the CAM job (cut through)"),
             ("feat", "Internal feature: dado, groove, rabbet, slot (pocket)"),
             ("rip", "Rip line: slat strip 9 mm"), ("rip2", "Rip line: tongue strip 6 mm")]
    for i, (cls, s) in enumerate(items):
        y = lg + i * 10
        els.append('<line x1="40" y1="%.1f" x2="80" y2="%.1f" class="%s"/>' % (y, y, cls))
        els.append(text(86, y + 2, s, 5))
    y = lg + len(items) * 10
    els.append('<circle cx="60" cy="%.1f" r="2" class="tab"/>' % y)
    els.append(text(86, y + 2, "Tab, 12 mm wide x 6 mm high (3 mm on the drawer bottom); 8 per part, on the cutter path", 5))
    y += 10
    els.append(arrow(45, y))
    els.append(text(86, y + 2, "Grain direction", 5))
    y += 10
    els.append('<circle cx="60" cy="%.1f" r="2.5" class="origin"/>' % y)
    els.append(text(86, y + 2, "X0 Y0 origin (front-left of the blank; the machined face is up = inside face; show face down)", 5))
    Ht = y + 20
    css = """
  .blank{fill:none;stroke:#000;stroke-width:1.6}
  .raw{fill:#fbf6ec;stroke:#6b4f23;stroke-width:0.6}
  .board{fill:#f6ead2;stroke:#8a6d3b;stroke-width:0.6;stroke-dasharray:6 3}
  .part{fill:#fff;fill-opacity:0.85;stroke:#1f5fbf;stroke-width:0.8}
  .feat{fill:#cfe0f7;stroke:#1f5fbf;stroke-width:0.35;stroke-dasharray:1 1.2}
  .rip{fill:#fff7e6;stroke:#b24a00;stroke-width:0.25}
  .rip2{fill:#fde3d0;stroke:#b24a00;stroke-width:0.25;stroke-dasharray:2 1}
  .tab{fill:#d62728;stroke:none}
  .origin{fill:#d62728;stroke:none}
  .grain{stroke:#8a6d3b;stroke-width:0.6}
  text{font-family:Arial,Helvetica,sans-serif;fill:#222}
  .small{fill:#777}.plbl{fill:#1f3f7f}"""
    svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<svg xmlns="http://www.w3.org/2000/svg" width="%.0fmm" height="%.0fmm" viewBox="0 0 %.0f %.0f">\n'
           '<style>%s\n</style>\n<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
           '<path d="M0,0 L10,5 L0,10 z" fill="#8a6d3b"/></marker></defs>\n'
           '<rect width="100%%" height="100%%" fill="white"/>\n%s\n</svg>\n') % (W, Ht, W, Ht, css, "\n".join(els))
    with open(SVG, "w", encoding="utf-8") as f:
        f.write(svg)
    return SVG


def run():
    try:
        import FreeCAD  # noqa: F401
        data = export()
    except ImportError:
        with open(JSON) as f:
            data = json.load(f)
    return draw(data)


if __name__ == "__main__" or __name__ == "__builtin__" or "FreeCAD" in globals():
    print(run())

# Panel layout drawing: first how the four boards are crosscut and ripped, then each glued panel with the board strips it is made from, and the 2D
# profiles of the parts nested on it by the CAM jobs.
#
# Two steps, both rerunnable:
#   1. In FreeCAD (CAM file open or openable):  exec(open(r"D:\projects\breadbox\panels_layout.py").read())
#      -> writes panels_layout.json (part outlines, features and tabs, read from BreadBox_CAM_12mm),
#         then draws the SVG.
#   2. Without FreeCAD:  python panels_layout.py   -> redraws panels_layout.svg from the JSON.
# Both steps also write panels_layout.pdf: one US Letter landscape page per section (boards, P1a-P3,
# P4), each at a standard scale, printed with headless Brave (or Chrome / Edge).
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


# ------------------------------------------------------------------ PDF, one page per section
PDF = os.path.join(HERE, "panels_layout.pdf")
PER_OP = os.path.join(HERE, "cam", "param_v2", "per_op")
PAGE_W, PAGE_H = 279.4, 215.9          # US Letter landscape, mm
SCALES = (2, 3, 4, 5, 6, 8, 10, 12)
PAGE_CSS = """
  .blank{fill:none;stroke:#000;stroke-width:0.45}
  .raw{fill:#fbf6ec;stroke:#6b4f23;stroke-width:0.2}
  .board{fill:#f6ead2;stroke:#8a6d3b;stroke-width:0.2;stroke-dasharray:1.5 0.8}
  .part{fill:#fff;fill-opacity:0.85;stroke:#1f5fbf;stroke-width:0.25}
  .feat{fill:#cfe0f7;stroke:#1f5fbf;stroke-width:0.12;stroke-dasharray:0.4 0.4}
  .rip{fill:#fff7e6;stroke:#b24a00;stroke-width:0.1}
  .rip2{fill:#fde3d0;stroke:#b24a00;stroke-width:0.1;stroke-dasharray:0.6 0.3}
  .tab{fill:#d62728;stroke:none}
  .origin{fill:#d62728;stroke:none}
  .grain{stroke:#8a6d3b;stroke-width:0.25}
  .dim{stroke:#333;stroke-width:0.12;fill:none}
  .tb{fill:none;stroke:#000;stroke-width:0.3}
  .sb0{fill:#000}.sb1{fill:#fff;stroke:#000;stroke-width:0.15}
  text{font-family:Arial,Helvetica,sans-serif;fill:#222}
  .small{fill:#666}.plbl{fill:#1f3f7f}.origin-t{fill:#d62728}"""


def _mi(mm):
    return "%.1f mm (%.2f in)" % (mm, mm / IN)


class Page:
    def __init__(self):
        self.els = []

    def t(self, x, y, s, size=2.4, anchor="start", cls="", rot=0):
        tr = ' transform="rotate(%g %.2f %.2f)"' % (rot, x, y) if rot else ""
        self.els.append('<text x="%.2f" y="%.2f" font-size="%g" text-anchor="%s" class="%s"%s>%s</text>' % (
            x, y, size, anchor, cls, tr, s.replace("&", "&amp;").replace("<", "&lt;")))

    def a(self, s):
        self.els.append(s)

    def rect(self, x, y, w, h, cls="", extra=""):
        self.a('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" class="%s" %s/>' % (x, y, w, h, cls, extra))

    def hdim(self, x0, x1, y, label, size=2.0):
        self.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="dim" marker-start="url(#da)" marker-end="url(#da)"/>' % (x0, y, x1, y))
        self.t((x0 + x1) / 2, y - 0.8, label, size, "middle")

    def vdim(self, x, y0, y1, label, size=2.0):
        self.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="dim" marker-start="url(#da)" marker-end="url(#da)"/>' % (x, y0, x, y1))
        self.t(x - 0.8, (y0 + y1) / 2, label, size, "middle", rot=-90)

    def scale_bar(self, x, y, k, total_mm):
        step = total_mm / 4.0
        for i in range(4):
            self.rect(x + i * step / k, y, step / k, 1.2, "sb%d" % (i % 2))
            self.t(x + i * step / k, y + 3.6, "%g" % (i * step), 1.8, "middle")
        self.t(x + total_mm / k, y + 3.6, "%g mm" % total_mm, 1.8, "middle")
        inch = 4 if total_mm < 200 else (8 if total_mm < 400 else 24)
        for i in range(4):
            self.rect(x + i * inch * IN / 4 / k, y + 5.5, inch * IN / 4 / k, 1.2, "sb%d" % (i % 2))
        self.t(x, y + 9.4, "0", 1.8, "middle")
        self.t(x + inch * IN / k, y + 9.4, "%g in" % inch, 1.8, "middle")

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">'
                '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" orient="auto">'
                '<path d="M0,0 L10,5 L0,10 z" fill="#8a6d3b"/></marker>'
                '<marker id="da" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
                '<path d="M0,2 L10,5 L0,8 z" fill="#333"/></marker></defs>\n%s\n</svg>') % (
                    PAGE_W, PAGE_H - 0.5, PAGE_W, PAGE_H - 0.5, "\n".join(self.els))


def _nc_files(job):
    return sorted(f[len(job) + 1:-3] for f in os.listdir(PER_OP) if f.startswith(job + "-") and f.endswith(".nc"))


def _title_block(pg, num, total, title, job, thick, k, files, note):
    x0, y0, w, h = 10.0, PAGE_H - 52.0, PAGE_W - 20.0, 42.0
    pg.rect(x0, y0, w, h, "tb")
    pg.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="tb"/>' % (x0 + 128, y0, x0 + 128, y0 + h))
    pg.t(x0 + 2, y0 + 5, title, 3.2)
    pg.t(x0 + 2, y0 + 10, "CNC job: %s" % (job or "- (table saw / board prep)"), 2.4)
    pg.t(x0 + 2, y0 + 14, "Stock: %s" % thick, 2.4)
    pg.t(x0 + 2, y0 + 18, "Scale 1:%d on US Letter landscape (print at 100%%, no fit-to-page)" % k, 2.2)
    if job:
        pg.a('<circle cx="%.2f" cy="%.2f" r="0.9" class="origin"/>' % (x0 + 3, y0 + 21.6))
        pg.t(x0 + 5, y0 + 22.4, "X0 Y0 = front-left corner of the blank (G54); Z0 = spoilboard", 2.0)
        pg.t(x0 + 5, y0 + 25.4, "Machined face up = inside face; show face down", 2.0)
    for i, ln in enumerate(note):
        pg.t(x0 + 2, y0 + 29 + i * 3, ln, 1.9, cls="small")
    pg.t(x0 + 2, y0 - 13, "Scale 1:%d" % k, 2.4)
    pg.scale_bar(x0 + 22, y0 - 15, k, 100 if k <= 3 else (200 if k <= 6 else 1000))
    pg.t(x0 + w - 2, y0 + h - 2, "Bread box - 12 mm ash - page %d of %d" % (num, total), 2.0, "end", "small")
    if files:
        pg.t(x0 + 130, y0 + 4.5, ".nc files in run order (cam\\param_v2\\per_op\\%s-*.nc)" % job, 2.2)
        per_col = max(8, (len(files) + 1) // 2)
        cw = (w - 132) / 2
        dy = min(3.0, 31.0 / per_col)
        for i, f in enumerate(files):
            c, r = divmod(i, per_col)
            pg.t(x0 + 130 + c * cw, y0 + 8.5 + r * dy, f, 1.65)


def _fit(wmm, hmm, aw, ah):
    for k in SCALES:
        if wmm / k <= aw and hmm / k <= ah:
            return k
    return SCALES[-1]


def _legend(pg, x, y):
    items = [("blank", "Panel / CNC blank outline (finished size)"),
             ("board", "Board strip (glue-up) or crosscut piece"),
             ("part", "Part profile as nested in the CAM job (cut through)"),
             ("feat", "Internal feature: dado, groove, rabbet, slot (pocket)"),
             ("rip", "Rip line: slat strip 9 mm"), ("rip2", "Rip line: tongue strip 6 mm")]
    pg.t(x, y - 3, "Legend (all pages)", 2.6)
    for i, (cls, s) in enumerate(items):
        yy = y + i * 4
        pg.rect(x, yy - 1.2, 10, 2.4, cls)
        pg.t(x + 13, yy + 0.8, s, 2.1)
    yy = y + len(items) * 4
    pg.a('<circle cx="%.2f" cy="%.2f" r="0.8" class="tab"/>' % (x + 5, yy))
    pg.t(x + 13, yy + 0.8, "Tab, 12 mm wide x 6 mm high (3 mm on the drawer bottom); 8 per part, on the cutter path", 2.1)
    yy += 4
    pg.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="grain" marker-end="url(#ar)"/>' % (x, yy, x + 10, yy))
    pg.t(x + 13, yy + 0.8, "Grain direction", 2.1)
    yy += 4
    pg.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="dim" marker-start="url(#da)" marker-end="url(#da)"/>' % (x, yy, x + 10, yy))
    pg.t(x + 13, yy + 0.8, "Dimension (mm and inches)", 2.1)
    yy += 4
    pg.a('<circle cx="%.2f" cy="%.2f" r="0.9" class="origin"/>' % (x + 5, yy))
    pg.t(x + 13, yy + 0.8, "X0 Y0 origin of the blank", 2.1)


def _boards_page(m, total):
    pg = Page()
    k = 12
    s = IN / k
    ox, y = 14.0, 22.0
    pg.t(10, 12, "1. Breaking down the four ash boards - crosscut first, then rip", 4)
    pg.t(10, 17, "1 in end trim at each board end, 1/4 in straight-line rip on each edge, 1/8 in kerf. "
                 "Every crosscut is 4 in longer than its panel (2 in spare at each end).", 2.3, cls="small")
    for b in "ABCD":
        Wb = m.BOARDS[b]
        pg.t(ox, y + 3, "Board %s - %g in x 9 ft (%.0f x %.0f mm)" % (b, Wb, Wb * IN, m.BOARD_L * IN), 2.4)
        y += 5
        pg.rect(ox, y, m.BOARD_L * s, Wb * s, "raw")
        x = ox + m.END_TRIM * s
        for p, rips in m.PLAN[b]:
            L = m.cutlen(p)
            yy = y + m.STRAIGHTEN * s
            for w, lab in rips:
                key = "spare" if lab == "spare" else ("P4" if lab.startswith("P4") else p)
                pg.a('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="#444" stroke-width="0.12"/>' % (
                    x, yy, L * s, w * s, m.COL[key]))
                short = lab.split(" (")[0]
                pg.t(x + 1, yy + w * s / 2 + 0.7, "%s  %g x %.2f in" % (short, L, w), 1.9)
                yy += (w + m.KERF) * s
            x += (L + m.KERF) * s
        pg.t(x + 1.5, y + Wb * s / 2 + 0.8, "%.0f in left" % m.leftover(b), 2.0, cls="small")
        y += Wb * s + 4
    pg.t(ox, y + 2, "Board B: cut the 18 in P4 piece from the spare P1b half strip; 14 in of that strip is left.", 2.1, cls="small")
    _legend(pg, 150, y + 12)
    _title_block(pg, 1, total, "Board breakdown (boards A-D)", None, "4/4 rough ash, planed to 12 mm after glue-up", k, [],
                 ["Strip labels give the glue order (P1a-1, -2 ...); alternate the growth rings strip to strip.",
                  "Details: cutlist_ash_boards.md. Drawing in mm; inch sizes in the labels."])
    return pg, k


def _gaps(parts):
    out = []
    for a in parts:
        ax0, ay0, ax1, ay1 = a["bbox"]
        for b in parts:
            if a is b:
                continue
            bx0, by0, bx1, by1 = b["bbox"]
            lo, hi = max(ay0, by0), min(ay1, by1)
            if hi - lo > 5 and bx0 >= ax1 - 0.1:
                if not any(c is not a and c is not b and c["bbox"][0] >= ax1 - 0.1 and c["bbox"][2] <= bx0 + 0.1
                           and min(c["bbox"][3], hi) - max(c["bbox"][1], lo) > 0 for c in parts):
                    out.append(("h", ax1, bx0, (lo + hi) / 2))
            lo, hi = max(ax0, bx0), min(ax1, bx1)
            if hi - lo > 5 and by0 >= ay1 - 0.1:
                out.append(("v", ay1, by0, (lo + hi) / 2))
    return out


def _panel_page(num, total, pid, d, m, strips):
    pg = Page()
    JOINT = m.JOINT * IN
    ENDT = (m.LEN_ADD / 2) * IN
    L, Wb, T = d["blank"]
    st = strips[pid]
    n = len(st)
    glued = sum(w * IN for _, _, w in st) - JOINT * (n - 1)
    tot_w, tot_h = L + 2 * ENDT, max(glued, Wb)
    aw, ah = PAGE_W - 20 - 34 - 22, PAGE_H - 52 - 22 - 22
    k = _fit(tot_w, tot_h, aw, ah)
    ox = 10 + 34 + (aw - tot_w / k) / 2
    oy = 24 + (ah - tot_h / k) / 2

    def P(x, y):
        return ox + x / k, oy + y / k

    pg.t(10, 12, "%d. %s %s" % (num, pid, d["title"]), 4)
    pg.t(10, 17, "Blank %s x %s x %g mm. Glued from %d strips, %s wide after jointing; crosscut pieces %g in long." % (
        _mi(L), _mi(Wb), T, n, _mi(glued), m.cutlen(pid)), 2.3, cls="small")
    by = (glued - Wb) / 2
    y = 0.0
    for i, (lab, b, w) in enumerate(st):
        ww = w * IN - (JOINT / 2 if i > 0 else 0) - (JOINT / 2 if i < n - 1 else 0)
        x0, y0 = P(0, y)
        pg.rect(x0, y0, tot_w / k, ww / k, "board")
        pg.t(x0 - 1.5, y0 + ww / k / 2 - 0.4, "%s  board %s" % (lab, b), 2.0, "end")
        pg.t(x0 - 1.5, y0 + ww / k / 2 + 2.3, "%.2f in (%.1f mm)" % (w, w * IN), 1.8, "end", "small")
        pg.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="grain" marker-end="url(#ar)"/>' % (
            x0 + 1, y0 + ww / k / 2, x0 + 7, y0 + ww / k / 2))
        y += ww
    bx, byy = P(ENDT, by)
    pg.rect(bx, byy, L / k, Wb / k, "blank")
    pg.a('<circle cx="%.2f" cy="%.2f" r="0.9" class="origin"/>' % (bx, byy + Wb / k))
    pg.t(bx + 1.2, byy + Wb / k + 3, "X0 Y0", 2.0, cls="origin-t")

    def M(x, yv):
        return P(ENDT + x, by + Wb - yv)

    def pts(poly):
        return " ".join("%.2f,%.2f" % M(x, yv) for x, yv in poly)

    for p in d["parts"]:
        pg.a('<polygon points="%s" class="part"/>' % pts(p["outline"]))
        for h in p["holes"]:
            pg.a('<polygon points="%s" class="feat"/>' % pts(h))
        for f in p["features"]:
            dd = " ".join("M" + pts(w).replace(" ", " L") + " Z" for w in f)
            pg.a('<path d="%s" class="feat" fill-rule="evenodd"/>' % dd)
        for tx, ty in p["tabs"]:
            cx, cy = M(tx, ty)
            pg.a('<circle cx="%.2f" cy="%.2f" r="0.7" class="tab"/>' % (cx, cy))
        x0, y0, x1, y1 = p["bbox"]
        cx, cy = M((x0 + x1) / 2, (y0 + y1) / 2)
        pg.t(cx, cy - 0.5, p["name"], 2.6, "middle", "plbl")
        pg.t(cx, cy + 2.6, "%.0f x %.0f mm (%.2f x %.2f in)" % (x1 - x0, y1 - y0, (x1 - x0) / IN, (y1 - y0) / IN), 1.9, "middle", "plbl")
        pg.t(cx, cy + 5.2, "at X %.1f, Y %.1f" % (x0, y0), 1.7, "middle", "small")
    for kind, a, b, c in _gaps(d["parts"]):
        if kind == "h":
            (xa, yc), (xb, _) = M(a, c), M(b, c)
            pg.hdim(xa, xb, yc, "%.1f mm" % (b - a), 1.8)
            pg.t((xa + xb) / 2, yc + 2.4, "%.2f in" % ((b - a) / IN), 1.8, "middle")
        else:
            (xc, ya), (_, yb) = M(c, a), M(c, b)
            pg.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="dim" marker-start="url(#da)" marker-end="url(#da)"/>' % (xc, yb, xc, ya))
            pg.t(xc + 1.2, (ya + yb) / 2 + 0.7, "%.1f mm (%.2f in)" % (b - a, (b - a) / IN), 1.8)
    # blank size
    pg.hdim(bx, bx + L / k, P(0, 0)[1] - 3, "blank " + _mi(L), 2.0)
    xr = P(tot_w, 0)[0] + 5
    pg.vdim(xr, byy, byy + Wb / k, "blank " + _mi(Wb), 2.0)
    pg.vdim(xr + 7, P(0, 0)[1], P(0, glued)[1], "glued " + _mi(glued), 2.0)
    note = ["Edge gaps 12 mm (BackTop: 10 mm front and back). Between parts: 49.4 mm = 1 in + 2 tab widths;",
            "Top above Shelf 38.1 mm. Every gap leaves at least 1 in of solid wood between the cutter paths.",
            "Trim the glue-up square to the blank size before it goes on the CNC. Legend on page 1."]
    thick = "%g mm (%.3f in)" % (T, T / IN) + (" - plane a 12 mm glue-up down" if T < 12 else "")
    _title_block(pg, num, total, "%s - %s" % (pid, d["title"]), d["job"], thick, k, _nc_files(d["job"]), note)
    return pg, k


def _p4_page(num, total, m):
    pg = Page()
    L4 = 338.0
    cut = m.cutlen("P4") * IN
    pieces = [("B full width", m.usable("B") * IN), ("B half (from the P1b piece)", m.halves("B") * IN)]
    tot_h = sum(w for _, w in pieces) + 20
    aw, ah = PAGE_W - 20 - 50, PAGE_H - 52 - 22 - 22
    k = _fit(cut, tot_h, aw, ah)
    ox, oy = 10 + 42 + (aw - cut / k) / 2, 30.0
    pg.t(10, 12, "%d. P4 Slats and tongues - two %g in pieces of board B, planed to 12 mm, NOT glued" % (num, m.cutlen("P4")), 4)
    pg.t(10, 17, "Rip on the table saw: 20 strips 338 x 9 mm (plane to 8 mm -> 18 slats 338 x 12 x 8 + 2 spare); "
                 "3 strips 338 x 6 mm -> 36 tongues 20 x 8 x 6 (+6 spare).", 2.3, cls="small")
    y = oy
    tops = []
    for b, w in pieces:
        pg.rect(ox, y, cut / k, w / k, "board")
        pg.t(ox - 1.5, y + w / k / 2, b, 2.0, "end")
        pg.t(ox - 1.5, y + w / k / 2 + 2.6, "%.2f in (%.1f mm)" % (w / IN, w), 1.8, "end", "small")
        tops.append(y)
        y += (w + 20) / k
    kerf = m.KERF * IN
    piece, used = 0, 0.0
    rips = [("slat", 9.0)] * 20 + [("tongue", 6.0)] * 3
    for kind, w in rips:
        if used + w > pieces[piece][1]:
            piece += 1
            used = 0.0
        y0 = tops[piece] + used / k
        pg.rect(ox + (cut - L4) / 2 / k, y0, L4 / k, w / k, "rip" if kind == "slat" else "rip2")
        used += w + kerf
    pg.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="grain" marker-end="url(#ar)"/>' % (
        ox + cut / k - 20, oy - 2, ox + cut / k - 8, oy - 2))
    pg.hdim(ox, ox + cut / k, oy - 5, "piece %g in (%.0f mm)" % (m.cutlen("P4"), cut), 2.0)
    pg.hdim(ox + (cut - L4) / 2 / k, ox + (cut + L4) / 2 / k, y + 2, "strips " + _mi(L4), 2.0)
    _title_block(pg, num, total, "P4 - Slats and tongue strips (table saw)", None, "12 mm (0.472 in), planed board B", k, [],
                 ["Rip widths: slats 9 mm, tongues 6 mm, 1/8 in kerf. Slat strips are planed from 9 to 8 mm;",
                  "the 12 mm board thickness is the slat width. Tongues are crosscut at 20 mm. Legend on page 1."])
    return pg, k


def _browser():
    for c in (os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(c):
            return c
    return None


def pdf(data):
    """Writes panels_layout.pdf: page 1 the boards, then one page per panel (US Letter landscape)."""
    import subprocess
    import tempfile
    m, strips = boards()
    total = 7
    pages = [_boards_page(m, total)]
    for i, pid in enumerate(("P1a", "P1b", "P2a", "P2b", "P3")):
        pages.append(_panel_page(i + 2, total, pid, data[pid], m, strips))
    pages.append(_p4_page(7, total, m))
    html = ('<!doctype html><html><head><meta charset="utf-8"><style>@page{size:11in 8.5in;margin:0}'
            'body{margin:0}svg{display:block;page-break-after:always}svg:last-child{page-break-after:auto}%s</style>'
            '</head><body>%s</body></html>') % (PAGE_CSS, "\n".join(p.svg() for p, _ in pages))
    tmp = os.path.join(tempfile.gettempdir(), "panels_layout_pages.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(html)
    exe = _browser()
    if exe is None:
        raise RuntimeError("no Edge/Chrome/Brave found to print the PDF; open %s and print it" % tmp)
    if os.path.exists(PDF):
        os.remove(PDF)
    subprocess.run([exe, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + PDF,
                    "file:///" + tmp.replace("\\", "/")], check=True, capture_output=True, timeout=120)
    import time
    for _ in range(60):                 # Edge can hand the job to a running instance and return early
        if os.path.exists(PDF) and os.path.getsize(PDF) > 0:
            break
        time.sleep(0.5)
    return PDF, [k for _, k in pages]


def run():
    try:
        import FreeCAD  # noqa: F401
        data = export()
    except ImportError:
        with open(JSON) as f:
            data = json.load(f)
    out = draw(data)
    print(pdf(data))
    return out


if __name__ == "__main__" or __name__ == "__builtin__" or "FreeCAD" in globals():
    print(run())

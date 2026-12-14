# Panel layout drawing: first how the four boards are crosscut and ripped, then each glued panel with the board strips it is made from, and the 2D
# profiles of the parts nested on it by the CAM jobs.
#
# Two steps, both rerunnable:
#   1. In FreeCAD (CAM file open or openable):  exec(open(r"D:\projects\breadbox\panels_layout.py").read())
#      -> writes panels_layout.json (part outlines, features and tabs, read from BreadBox_CAM_12mm),
#         then draws the SVG.
#   2. Without FreeCAD:  python panels_layout.py   -> redraws panels_layout.svg from the JSON.
# Both steps also write panels_layout.pdf: one US Letter landscape page per section (boards, P1a-P3,
# P4 slat strips, P5 slat mat), each at a standard scale, printed with headless Brave (or Chrome / Edge).
# Board strips come from cutlist_ash_boards.py. Drawn in mm at 1:1 (prints to scale).

import json
import os

HERE = os.environ.get("BREADBOX_ROOT", r"D:\projects\breadbox")
JSON = os.path.join(HERE, "panels_layout.json")
SVG = os.path.join(HERE, "panels_layout.svg")
CAM_FILE = os.path.join(HERE, "cam", "param_v2", "BreadBox_CAM_12mm.FCStd")
IN = 25.4
JOBS = [("P1a", "J12_BoxSides", "Box sides"), ("P1b", "J12_BoxBackTop", "Box back and top"),
        ("P1c", "J12_Shelf", "Shelf"),
        ("P2a", "J12_Drawer", "Drawer"), ("P2b", "J12_SlicingBoard", "Slicing board"),
        ("P3", "J6_DrawerBottom", "Drawer bottom"),
        ("P4", "J7_SlatStrips", "Slat strips, method B (one of 6 blanks)"),
        ("P5", "J7_SlatMat", "Slat mat, method A (canvas under it)")]
PIDS = [j[0] for j in JOBS]
NOT_GLUED = ("P4",)     # six separate pieces of board D, each one blank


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
        vlines = []
        for o in doc.Objects:
            if not o.Name.startswith(job_label + "_") or o.Name.endswith("_Parts"):
                continue
            rest = o.Name[len(job_label) + 1:]
            if rest == "VLines":
                vlines = [[(round(e.Vertexes[0].X, 2), round(e.Vertexes[0].Y, 2)),
                           (round(e.Vertexes[-1].X, 2), round(e.Vertexes[-1].Y, 2))] for e in o.Shape.Edges]
                continue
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
        out[pid] = dict(job=job_label, title=title, blank=[bb.XLength, bb.YLength, T], parts=parts, vlines=vlines)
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
    for b, cuts in list(m.PLAN.items()) + [("D", m.PLAN_D_MAT)]:
        for p, rips in cuts:
            for w, lab in rips:
                q = lab.split("-")[0] if lab[:2] in ("P1", "P4", "P5") else p
                if lab.startswith(q):
                    strips.setdefault(q, []).append((lab, b, w))
    for p in strips:
        strips[p].sort()
    return m, strips


# 2026-12-10: P1a-P3 are already glued and planed (Max's measured sizes): no strips, the panel is the blank
DONE = ("P1a", "P1b", "P1c", "P2a", "P2b", "P3")


def _key(m, lab, p):
    return "spare" if lab == "spare" else (lab[:3] if lab[:3] in m.COL else p)


def _ends(m, pid, L):
    """Spare length at each end of a crosscut piece (mm)."""
    return (m.cutlen(pid) * IN - L) / 2


def board_section(m, y_off, text):
    """The four boards (drawn 1:3), crosscut into panel pieces and ripped into strips."""
    s = 1.0 / 3.0 * IN          # drawing mm per inch
    ox = 40.0
    els = [text(ox, y_off, "1. Breaking down the boards (drawn 1:3) - crosscut first, then rip. 1 in end trim, 1/4 in straight-line "
                "rip each edge, 1/8 in kerf. Pieces are 4 in longer than their panel (2 in spare each end); the %g in P4 slat pieces"
                " are cut after board D is planed to 7 mm. Board D is shown for method B." % m.SLAT_PIECE, 7)]
    y = y_off + 14
    for b in m.BOARD_ORDER:
        Wb = m.BOARDS[b]
        els.append(text(ox, y - 3, "Board %s - %g in x %g ft" % (b, Wb, m.blen(b) / 12), 6))
        els.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" class="raw"/>' % (ox, y, m.blen(b) * s, Wb * s))
        x = ox + m.END_TRIM * s
        for p, rips in m.PLAN[b]:
            L = m.cutlen(p)
            yy = y + m.STRAIGHTEN * s
            for w, lab in rips:
                key = _key(m, lab, p)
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

    els.append(text(20, 16, "Bread box - glued panels, board strips and CNC parts (12 mm ash, 1/4 in bit; 30 deg V-bit on the slat mat)", 9))
    els.append(text(20, 27, "Panels drawn 1:1 in mm (inch values in labels). X0 Y0 = front-left corner of each blank. Grain runs along X (left-right).", 5))
    y_off += 12
    for pid in PIDS:
        d = data[pid]
        L, Wb, T = d["blank"]
        st = [("glued panel (measured)", "-", Wb / IN)] if pid in DONE else strips[pid][:1] if pid in NOT_GLUED else strips[pid]
        n = len(st)
        glued = sum(w * IN for _, _, w in st) - JOINT * (n - 1)
        rough_w = glued
        ENDT = 0.0 if pid in DONE else _ends(m, pid, L)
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
        for (xa, ya), (xb, yb) in d.get("vlines", []):
            els.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="vg"/>' % (ox + xa, by + Wb - ya, ox + xb, by + Wb - yb))
        if pid in NOT_GLUED:
            els.append(text(ox, by + Wb + 16, "One piece of board D, %.0f mm (%.2f in) wide, NOT glued; blank %.0f x %.0f mm. Six such"
                            " pieces, %g in long, cut after D is planed to 7 mm: run the job once per piece." % (rough_w, rough_w / IN, L, Wb, m.SLAT_PIECE), 5))
        else:
            els.append(text(ox, by + Wb + 16, "Glued width %.0f mm (%.2f in) from %d strips; blank %.0f x %.0f mm. Cut pieces %.0f in long."
                            % (rough_w, rough_w / IN, n, L, Wb, m.cutlen(pid)), 5))
        y_off = oy + H + 30
    # legend
    lg = y_off + 10
    items = [("blank", "Panel / CNC blank outline (finished size)"),
             ("board", "Board strip (glue-up), label = board and width"),
             ("part", "Part profile as nested in the CAM job (cut through)"),
             ("feat", "Internal feature: dado, groove, rabbet, slot (pocket)"),
             ("vg", "V-groove (T3, 30 deg V-bit) between slats on the mat")]
    for i, (cls, s) in enumerate(items):
        y = lg + i * 10
        els.append('<line x1="40" y1="%.1f" x2="80" y2="%.1f" class="%s"/>' % (y, y, cls))
        els.append(text(86, y + 2, s, 5))
    y = lg + len(items) * 10
    els.append('<circle cx="60" cy="%.1f" r="2" class="tab"/>' % y)
    els.append(text(86, y + 2, "Tab, 12 mm wide x 6 mm high, 8 per part (3 mm high on the drawer bottom; 4 per slat strip, 3 mm high; none on the mat)", 5))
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
  .vg{stroke:#b24a00;stroke-width:0.5;fill:none}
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
  .vg{stroke:#b24a00;stroke-width:0.2;fill:none}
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
        pg.t(x0 + 5, y0 + 25.4, "Canvas down: the wood face up is the OUTSIDE of the door (V-joints show)" if job == "J7_SlatMat"
             else ("Either face up (plain strips)" if job == "J7_SlatStrips" else "Machined face up = inside face; show face down"), 2.0)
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
             ("vg", "V-groove (T3, 30 deg V-bit) between slats on the mat")]
    pg.t(x, y - 3, "Legend (all pages)", 2.6)
    for i, (cls, s) in enumerate(items):
        yy = y + i * 4
        pg.rect(x, yy - 1.2, 10, 2.4, cls)
        pg.t(x + 13, yy + 0.8, s, 2.1)
    yy = y + len(items) * 4
    pg.a('<circle cx="%.2f" cy="%.2f" r="0.8" class="tab"/>' % (x + 5, yy))
    pg.t(x + 13, yy + 0.8, "Tab 12 x 6 mm high, 8 per part on outer edges only (3 mm high on P3; 4 per slat strip; none on P5)", 2.1)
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
    k = 20
    s = IN / k
    ox, y = 14.0, 22.0
    pg.t(10, 12, "1. Breaking down the ash boards (new boards A, B, C, E and D) - crosscut first, then rip", 4)
    pg.t(10, 17, "1 in end trim at each board end, 1/4 in straight-line rip on each edge, 1/8 in kerf. "
                 "Crosscuts are 4 in longer than their panel (2 in spare at each end), except the %g in P4 slat pieces." % m.SLAT_PIECE, 2.3, cls="small")
    rows = [(b, m.PLAN[b], "") for b in m.BOARD_ORDER] + [("D", m.PLAN_D_MAT, " - method A instead")]
    for b, plan, extra in rows:
        Wb = m.BOARDS[b]
        pg.t(ox, y + 3, "Board %s%s - %g in x %g ft (%.0f x %.0f mm)%s" % (
            b, extra, Wb, m.blen(b) / 12, Wb * IN, m.blen(b) * IN,
            ": plane to 7 mm FIRST, then cut the %g in P4 pieces" % m.SLAT_PIECE if b == "D" and not extra else ""), 2.4)
        y += 5
        pg.rect(ox, y, m.blen(b) * s, Wb * s, "raw")
        x = ox + m.END_TRIM * s
        for p, rips in plan:
            L = m.cutlen(p)
            yy = y + m.STRAIGHTEN * s
            for w, lab in rips:
                key = _key(m, lab, p)
                pg.a('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="#444" stroke-width="0.12"/>' % (
                    x, yy, L * s, w * s, m.COL[key]))
                short = lab.split(" (")[0]
                pg.t(x + 1, yy + w * s / 2 + 0.7, "%s  %g x %.2f in" % (short, L, w), 1.9)
                yy += (w + m.KERF) * s
            x += (L + m.KERF) * s
        pg.t(x + 1.5, y + Wb * s / 2 + 0.8, "%.0f in left" % m.leftover(b, plan), 2.0, cls="small")
        y += Wb * s + 4
    pg.t(ox, y + 2, "Cut P1c-5 (%g in) from the spare half of the P1b piece on B, and P1a-5 (%g in) from the spare half of the P2a piece on C. "
                    "Board D makes the slats by ONE method: P4 (six %g in pieces) or P5 (three %g in pieces glued)."
                    % (m.cutlen("P1c"), m.cutlen("P1a"), m.SLAT_PIECE, m.cutlen("P5")), 2.1, cls="small")
    _legend(pg, 170, 26)   # right of the boards (1:20 since the 2026-12-10 board plan)
    _title_block(pg, 1, total, "Board breakdown (boards A, B, C, E, D)", None, "4/4 rough ash: A, B, C, E planed to 12 mm, D to 7 mm", k, [],
                 ["Strip labels give the glue order (P1a-1, -2 ...); alternate the growth rings strip to strip.",
                  "Details: cutlist_ash_boards.md. Drawing in mm; inch sizes in the labels."])
    return pg, k


def _panels_page(m, total, data):
    """Page 1: the panels on hand (already glued) and what each one makes; legend."""
    pg = Page()
    pg.t(10, 12, "1. Panels - box 394.5 W x 249.2 D x 332.5 H mm, sized to fit the panels already glued", 4)
    pg.t(10, 17, "P1a to P3 are glued and planed (Max's measured sizes). The box is the largest the lid-under-top design allows on them. "
                 "P4 or P5 (slats) is new stock from a 7 mm board.", 2.3, cls="small")
    y = 28
    for i, h in enumerate(("Panel", "Size (in)", "Size (mm)", "Job", "Parts")):
        pg.t(14 + (0, 20, 48, 82, 122)[i], y, h, 2.4)
    for pid in PIDS:
        y += 5
        L, Wb, T = data[pid]["blank"]
        parts = ", ".join("%s %.0f x %.0f" % (p["name"], p["bbox"][2] - p["bbox"][0], p["bbox"][3] - p["bbox"][1])
                          for p in data[pid]["parts"])
        row = (pid, "%.2f x %.2f" % (L / IN, Wb / IN), "%.0f x %.0f x %g" % (L, Wb, T), data[pid]["job"], parts)
        for i, c in enumerate(row):
            pg.t(14 + (0, 20, 48, 82, 122)[i], y, c, 2.1 if i < 4 else 1.9)
    y += 10
    for ln in ["Limits: the shelf panel (P1c, 10.5 in wide) sets the depth; the back and top panel (P1b, 31.5 in long) sets the width;",
               "the depth then limits the height, because the open lid lies flat under the Top. The front bend of the lid is R24.",
               "Spacing (Max): 3/8 in between parts, at least 3/8 in to the long-grain edges, at least 1 in to the ends (on P1b the cut may come to 1/4 in from the ends)."]:
        pg.t(14, y, ln, 2.2)
        y += 4
    _legend(pg, 170, y + 10)
    _title_block(pg, 1, total, "Panels and parts", None, "12 mm ash panels (P3 6.35 mm), already glued and planed", 1, [],
                 ["Grain runs along X (the panel length) on every page.", "Drawing in mm; inch sizes in the labels."])
    return pg, 1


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
    ENDT = 0.0 if pid in DONE else _ends(m, pid, L)
    st = [("glued panel", "measured", Wb / IN)] if pid in DONE else strips[pid][:1] if pid in NOT_GLUED else strips[pid]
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
    if pid in DONE:
        pg.t(10, 17, "Panel %s x %s x %g mm, already glued and planed (measured). It goes on the CNC as it is, untrimmed; "
                     "the parts are centred on it." % (_mi(L), _mi(Wb), T), 2.3, cls="small")
    elif pid in NOT_GLUED:
        pg.t(10, 17, "Blank %s x %s x %g mm. One piece of board D (planed to 7 mm), %s wide, NOT glued; five pieces %g in long, "
                     "the job runs once per piece." % (_mi(L), _mi(Wb), T, _mi(glued), m.cutlen(pid)), 2.3, cls="small")
    else:
        pg.t(10, 17, "Blank %s x %s x %g mm. Glued from %d strips, %s wide after jointing; crosscut pieces %g in long." % (
            _mi(L), _mi(Wb), T, n, _mi(glued), m.cutlen(pid)), 2.3, cls="small")
    by = (glued - Wb) / 2
    y = 0.0
    for i, (lab, b, w) in enumerate(st):
        ww = w * IN - (JOINT / 2 if i > 0 else 0) - (JOINT / 2 if i < n - 1 else 0)
        x0, y0 = P(0, y)
        pg.rect(x0, y0, tot_w / k, ww / k, "board")
        pg.t(x0 - 1.5, y0 + ww / k / 2 - 0.4, lab if pid in DONE else "%s  board %s" % (lab, b), 2.0, "end")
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
    for (xa, ya), (xb, yb) in d.get("vlines", []):
        (x1_, y1_), (x2_, y2_) = M(xa, ya), M(xb, yb)
        pg.a('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="vg"/>' % (x1_, y1_, x2_, y2_))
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
    if pid not in DONE:
        pg.vdim(xr + 7, P(0, 0)[1], P(0, glued)[1], "glued " + _mi(glued), 2.0)
    note = ["Parts centred on the panel: 3/8 in (9.5 mm) between parts, at least 3/8 in to the long edges and 1 in",
            "to the ends. The two cutter paths between parts overlap, so tabs sit only on edges facing the panel edge.",
            "Do NOT trim the panel. Measure it: if it differs from the size above, tell Claude before cutting. Legend on page 1."]
    thick = "%g mm (%.3f in)" % (T, T / IN) + (" - plane a 12 mm glue-up down" if T < 12 else "")
    if pid == "P4":
        note = ["4 strips 372 x 12 x 7 per blank, 12 mm apart (10 mm edge margins). 4 tabs per strip, 3 mm high.",
                "Run the job on all five pieces: 20 strips, 19 needed + 1 spare. Cut the tabs with a knife, sand flush.",
                "Legend on page 1."]
        thick = "7 mm (0.276 in) - board D planed to 7 mm"
    elif pid == "P5":
        note = ["Canvas DOWN on the spoilboard; Z0 = spoilboard, stock top Z 8 = 7 mm wood + 1 mm canvas (measure it).",
                "No tabs: tape or clamp the mat OUTSIDE the trim line. T3 (30 deg V-bit) first: 18 V-grooves at 12 mm,",
                "stopping 0.2 mm above the canvas; then T2 trims the edges and ends (wood only). Legend on page 1."]
        thick = "8 mm (0.315 in): 7 mm ash glued up from 3 strips of D + 1 mm canvas"
    _title_block(pg, num, total, "%s - %s" % (pid, d["title"]), d["job"], thick, k, _nc_files(d["job"]), note)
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
    total = 1 + len(PIDS)
    pages = [_panels_page(m, total, data)]
    for i, pid in enumerate(PIDS):
        pages.append(_panel_page(i + 2, total, pid, data[pid], m, strips))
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

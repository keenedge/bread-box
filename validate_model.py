# Checks for BreadBox_param_v2: recompute state, sketches, part solids, overlaps,
# joint fills and the roll-top. Run inside FreeCAD with the document open:
#   import validate_model as VM; VM.full(App.getDocument("BreadBox_param_v2"))

import FreeCAD as App
import Part
from FreeCAD import Vector as V

PARTS = ["SideLeft", "SideRight", "Shelf", "Back", "Top", "TambourHandle", "DrawerFront", "DrawerPull",
         "SlicingBoard", "CrumbTray", "DrawerSideLeft", "DrawerSideRight", "DrawerBackPanel", "DrawerBottomPanel",
         "TailClip"]


def ev(doc, expr):
    q = doc.Dims.evalExpression(expr)
    return float(getattr(q, "Value", q))


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def audit(doc):
    """Errors, sketch DOF, invalid features, part solids and overlaps between parts and slats."""
    errs = []
    for o in doc.Objects:
        if not o.isValid():
            errs.append("state %s %s" % (o.Name, o.State))
        if o.isDerivedFrom("Sketcher::SketchObject") and (
                o.DoF or not o.FullyConstrained or o.ConflictingConstraints or o.RedundantConstraints
                or o.PartiallyRedundantConstraints or o.MalformedConstraints):
            errs.append("sketch %s DoF=%d" % (o.Name, o.DoF))
        if o.isDerivedFrom("PartDesign::Feature") and hasattr(o, "Shape") and (o.Shape.isNull() or not o.Shape.isValid()):
            errs.append("feature %s" % o.Name)
    items = []
    for n in PARTS:
        s = doc.getObject(n).Shape
        if not s.isValid() or len(s.Solids) != 1:
            errs.append("part %s solids=%d" % (n, len(s.Solids)))
        items.append((n, s))
    arr = doc.getObject("PathArray").Shape
    if len(arr.Solids) != doc.Dims.SlatCount:
        errs.append("slats %d" % len(arr.Solids))
    items += [("Slat%02d" % (i + 1), s) for i, s in enumerate(arr.Solids)]
    pairs = 0
    for i, (na, a) in enumerate(items):
        for nb, b in items[i + 1:]:
            if a.BoundBox.intersect(b.BoundBox):
                pairs += 1
                v = a.common(b).Volume
                if v > 1e-6:
                    errs.append("overlap %s/%s %.3f" % (na, nb, v))
    return errs, pairs


def joints(doc):
    """Volume of each joint box filled by parts; a gap is reported against the box volume."""
    g = lambda e: ev(doc, e)
    fx, W, w = g("Dims.DrawerX"), g("Dims.DrawerW"), g("Dims.DrawerWall")
    bd, ft, dd, H = g("Dims.BottomGrooveDepth"), g("Dims.FrontT"), g("Dims.DrawerDadoDepth"), g("Dims.DrawerH")
    y0 = g("Dims.DrawerInset - Dims.DrawerOpen")
    y_in = y0 + ft + g("Dims.DrawerInnerD")
    up, bt = g("Dims.BottomGrooveUp"), g("Dims.DrawerBottom")
    xl, xr = fx, fx + W
    wl, Wd, id_ = g("Dims.Wall"), g("Dims.Width"), g("Dims.BackY")
    td, tz, tw, tr = g("Dims.TopDadoDepth"), g("Dims.TopZ"), g("Dims.TopDadoW"), g("Dims.TopRadius + Dims.TopDadoStop")
    # 2026-12-03: the Top's lip (TopTongueT thick, at its top face) sits in rabbets along the top of the
    # sides and runs to the back face, over the Back's top edge.
    lz, Hh, Dp = g("Dims.Height - Dims.TopTongueT"), g("Dims.Height"), g("Dims.Depth")
    sd, sz, sw, st = g("Dims.ShelfDadoDepth"), g("Dims.BayHeight"), g("Dims.ShelfDadoW"), g("Dims.ShelfDadoStop")
    boxes = [
        ("front/sideL", box(xl, y0 + ft - dd, 0, xl + w, y0 + ft, H)),
        ("front/sideR", box(xr - w, y0 + ft - dd, 0, xr, y0 + ft, H)),
        ("sideL/back", box(xl + w - bd, y_in, 0, xl + w, y_in + w, H)),
        ("sideR/back", box(xr - w, y_in, 0, xr - w + bd, y_in + w, H)),
        ("bottom/sideL", box(xl + w - bd, y0 + ft - bd, up, xl + w, y_in + bd, up + bt)),
        ("bottom/sideR", box(xr - w, y0 + ft - bd, up, xr - w + bd, y_in + bd, up + bt)),
        ("bottom/front", box(xl + w, y0 + ft - bd, up, xr - w, y0 + ft, up + bt)),
        ("bottom/back", box(xl + w, y_in, up, xr - w, y_in + bd, up + bt)),
        ("top/sideL", box(wl - td, tr, lz, wl, Dp, Hh)),
        ("top/sideR", box(Wd - wl, tr, lz, Wd - wl + td, Dp, Hh)),
        ("shelf/sideL", box(wl - sd, st, sz, wl, id_ + sd, sz + sw)),
        ("shelf/sideR", box(Wd - wl, st, sz, Wd - wl + sd, id_ + sd, sz + sw)),
        ("shelf/back", box(wl, id_, sz, Wd - wl, id_ + sd, sz + sw)),
    ]
    out = []
    for name, b in boxes:
        parts = {}
        for n in PARTS:
            c = doc.getObject(n).Shape.common(b).Volume
            if c > 1e-6:
                parts[n] = round(c, 1)
        out.append((name, round(b.Volume, 1), round(b.Volume - sum(parts.values()), 2), parts))
    return out


def rolltop(doc):
    v = doc.Dims
    a = doc.getObject("PathArray").Shape
    top = doc.getObject("Top").Shape
    sides = [doc.getObject(n).Shape for n in ("SideLeft", "SideRight")]
    return dict(
        TrackSpare=round(v.TrackSpare.Value, 2), TrackLength=round(v.TrackLength.Value, 2),
        DoorMaxTravel=round(v.DoorMaxTravel.Value, 2), MinBend=round(v.MinBendRadius.Value, 2),
        back_gap=round(v.TopZ.Value - v.BackTopZ.Value, 2), depth=round(v.Depth.Value, 2),
        slats=v.SlatCount, drawer_open=round(v.DrawerOpen.Value, 2),
        slats_to_top=round(a.distToShape(top)[0], 3),
        slats_to_sides=round(min(a.distToShape(s)[0] for s in sides), 3),
        tongue_tip_x=round(min(s.BoundBox.XMin for s in a.Solids), 3),
        tail_z=round(min(s.BoundBox.ZMin for s in a.Solids), 2),
        tail_y=round(min(s.BoundBox.YMin for s in a.Solids[-1:]), 2), link_end_y=round(v.LinkEndY.Value, 2),
        clip_to_tail=round(doc.getObject("TailClip").Shape.distToShape(a.Solids[-1])[0], 3),
        handle_to_top=round(doc.getObject("TambourHandle").Shape.distToShape(top)[0], 4))


def full(doc, doors=(0.0, 0.5, 1.0)):
    # 2026-12-10: the drawer is tied to the tambour (DrawerOpen = DoorOpen * DoorMaxTravel), so one
    # setting moves both.
    v = doc.Dims
    door0 = v.DoorOpen
    report = []
    for door in doors:
        v.DoorOpen = door
        doc.recompute()
        errs, pairs = audit(doc)
        report.append(("door=%.1f drawer=%.1f" % (door, v.DrawerOpen.Value), pairs, errs, rolltop(doc)))
    v.DoorOpen = door0
    doc.recompute()
    return report


# ---------------------------------------------------------------------------
# 1/4in-only checks (2026-12-03). A flat endmill leaves inside corners at its
# radius: in pockets, where the walls meet in plan, and on outside profiles at
# concave corners of the outline. These checks build the material the cutter
# leaves behind and test it against every other part.

CNC_BODIES = ["SideLeft", "SideRight", "Shelf", "Back", "Top", "DrawerFront", "SlicingBoard",
              "DrawerSideLeft", "DrawerSideRight", "DrawerBackPanel", "DrawerBottomPanel"]


def _sketch_face(sk):
    return Part.makeFace(sk.Shape.Wires, "Part::FaceMakerBullseye")


def _opened(face, r):
    """Area of a planar face a cutter of radius r can sweep from inside."""
    try:
        inner = face.makeOffset2D(-r, 0)
    except Exception:
        return None
    if inner.isNull() or not inner.Faces or inner.Area < 1e-6:
        return None
    return inner.makeOffset2D(r, 0)


def _closed(face, r):
    """A planar outline after an outside profile with a cutter of radius r."""
    return face.makeOffset2D(r, 0).makeOffset2D(-r, 0)


def narrow_features(doc, limit=None):
    """Pocket features whose narrowest plan size is below MinCutW (or `limit`)."""
    limit = limit or doc.Dims.MinCutW.Value
    out = []
    for b in CNC_BODIES:
        for f in doc.getObject(b).Group:
            if f.TypeId != "PartDesign::Pocket":
                continue
            face = _sketch_face(f.Profile[0])
            for w in face.Faces:
                inner = w.makeOffset2D(-limit / 2.0 + 1e-3, 0)
                if inner.isNull() or not inner.Faces:
                    out.append((b, f.Name))
    return out


def corner_leftovers(doc, r=None):
    """Material the cutter leaves in pocket corners and at concave outline corners,
    in global coordinates, as (body, feature, shape)."""
    r = (r or doc.Dims.ToolDia.Value / 2.0) + 0.01
    out = []
    for b in CNC_BODIES:
        body = doc.getObject(b)
        removed = {}
        for f in body.Group:
            if f.TypeId in ("PartDesign::Pocket", "PartDesign::LinearPattern") and f.BaseFeature:
                removed[f.Name] = f.BaseFeature.Shape.cut(f.Shape)
        for f in body.Group:
            if f.TypeId != "PartDesign::Pocket":
                continue
            face = _sketch_face(f.Profile[0])
            n = face.Faces[0].normalAt(0, 0)
            cut = removed[f.Name]
            # The cutter may run anywhere that is not wood at this depth: in the pocket,
            # in deeper cuts it opens into, and past open edges of the part.
            pl = face.Faces[0].Surface
            dists = [pl.projectPoint(v.Point, "LowerDistance") * (1 if (v.Point - face.Faces[0].Vertexes[0].Point).dot(n) > 0 else -1)
                     for v in cut.Vertexes]
            mid = (max(dists) + min(dists)) / 2.0
            big = Part.Shape()
            for g in face.Faces:
                try:
                    o = Part.Face(g.OuterWire).makeOffset2D(30, 2)
                except Exception:
                    o = Part.Face(g.OuterWire).makeOffset2D(30, 0)
                big = o if big.isNull() else big.fuse(o)
            big = big.removeSplitter()
            sec = Part.Shape()
            try:
                slab = big.extrude(n * 0.01)
                slab.translate(n * (mid - 0.005))
                sec = body.Tip.Shape.common(slab)
                sec.translate(n * -(mid - 0.005))
            except Exception:
                pass
            secf = [g for g in sec.Faces if abs(abs(g.normalAt(0, 0).dot(n)) - 1) < 1e-6 and abs((g.CenterOfMass - face.Faces[0].Vertexes[0].Point).dot(n)) < 1e-4]
            allowed = big
            for g in secf:
                allowed = allowed.cut(g)
            allowed = allowed.removeSplitter()    # the pocket itself is empty at mid-depth
            reach = Part.Shape()
            for a in allowed.Faces:
                o = _opened(a, r)
                if o is not None:
                    reach = o if reach.isNull() else reach.fuse(o)
            left = face if reach.isNull() else face.cut(reach)
            if left.Area < 1e-6:
                continue
            depth = f.Shape.BoundBox.DiagonalLength
            prism = left.extrude(n * depth).fuse(left.extrude(n * -depth))
            mat = prism.common(cut)
            for k, v in removed.items():
                if k != f.Name and mat.Volume > 1e-6:
                    mat = mat.cut(v)
            if mat.Volume > 1e-6:
                mat.Placement = body.Placement.multiply(mat.Placement)
                out.append((b, f.Name, mat))
    # concave corners of outside profiles
    shelf = doc.Shelf
    f = _sketch_face(doc.ShelfSketch)
    extra = _closed(f, r).cut(f)
    if extra.Area > 1e-6:
        s = extra.extrude(f.Faces[0].normalAt(0, 0) * doc.ShelfPad.Length.Value)
        s.Placement = shelf.Placement.multiply(s.Placement)
        out.append(("Shelf", "outline", s))
    top = doc.Top
    u = _sketch_face(doc.TopSketch).fuse(_sketch_face(doc.TopTongueSketch)).removeSplitter()
    u = Part.Face(u.Faces[0].OuterWire) if len(u.Faces) == 1 else u
    extra = _closed(u, r).cut(u)
    if extra.Area > 1e-6:
        ear = doc.TopTongue.Shape.cut(doc.TopPad.Shape).BoundBox
        s = extra.extrude(V(0, 0, ear.ZLength))
        s.translate(V(0, 0, ear.ZMin))
        s.Placement = top.Placement.multiply(s.Placement)
        out.append(("Top", "outline", s))
    return out


def corner_clash(doc, doors=(0.0, 0.5, 1.0)):
    """Leftover corner material against every other part and the slats at each door position."""
    v = doc.Dims
    door0 = v.DoorOpen
    hits = []
    for door in doors:
        v.DoorOpen = door
        doc.recompute()
        left = corner_leftovers(doc)   # per position: the drawer moves with the door (2026-12-10)
        others = [(n, doc.getObject(n).Shape) for n in PARTS]
        others += [("Slat%02d" % (i + 1), s) for i, s in enumerate(doc.getObject("PathArray").Shape.Solids)]
        for b, feat, s in left:
            for n, o in others:
                if n == b or not s.BoundBox.intersect(o.BoundBox):
                    continue
                c = s.common(o).Volume
                if c > 1e-4:
                    hits.append((door, b, feat, n, round(c, 3)))
    v.DoorOpen = door0
    doc.recompute()
    return [(b, f, round(s.Volume, 2)) for b, f, s in left], hits

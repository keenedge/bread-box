"""Build the 3/4in chamfered slat panel in FreeCAD (run inside the FreeCAD GUI or freecadcmd).

Blank 5 7/8 x 19in x 7mm. X along the 19in, Y across, Z0 = spoilboard (bottom of the blank).
Six gap centrelines on a 1in (25.4mm) pitch give five 3/4in slats; the outer strips are waste.
Each gap: 90deg V-bit (T6) to 5.175mm below the top (10.35mm wide at the top = 1/4in slot + 2mm
chamfer on BOTH sides, because the V runs on the centreline), then 1/4in compression (T5) through.
Tool centre runs X 38.1 to 444.5mm (16in, centred), so the slats stay joined by ~35mm at each end.
"""
import FreeCAD as App
import Part
import Draft

IN = 25.4
STOCK_X, STOCK_Y, STOCK_Z = 19 * IN, (5 + 7 / 8) * IN, 7.0
SLAT, GAP, CHAMF = 0.75 * IN, 0.25 * IN, 2.0
N = 5
SPAN = N * SLAT + (N + 1) * GAP
Y0 = (STOCK_Y - SPAN) / 2 + GAP / 2
LINES = [Y0 + i * (SLAT + GAP) for i in range(N + 1)]
X_A, X_B = 1.5 * IN, STOCK_X - 1.5 * IN   # 16in tool-centre run, centred on the 19in
V_DEPTH = GAP / 2 + CHAMF            # 5.175
V_TIP = STOCK_Z - V_DEPTH            # 1.825
THRU = -0.2                          # 0.2mm into the spoilboard
DOC = "SlatPanel_3_4in_Chamfer"


def v_cut(y):
    """Volume swept by a 90deg V-bit from X_A to X_B with its tip at V_TIP."""
    top = STOCK_Z + 1.0
    h = top - V_TIP
    tri = Part.makePolygon([App.Vector(X_A, y, V_TIP), App.Vector(X_A, y - h, top),
                            App.Vector(X_A, y + h, top), App.Vector(X_A, y, V_TIP)])
    prism = Part.Face(tri).extrude(App.Vector(X_B - X_A, 0, 0))
    c1 = Part.makeCone(0, h, h, App.Vector(X_A, y, V_TIP))
    c2 = Part.makeCone(0, h, h, App.Vector(X_B, y, V_TIP))
    return prism.fuse([c1, c2])


def slot_cut(y):
    """Volume swept by the 1/4in compression bit, through the blank."""
    r = GAP / 2
    h = STOCK_Z + 1.0 - THRU
    box = Part.makeBox(X_B - X_A, GAP, h, App.Vector(X_A, y - r, THRU))
    e1 = Part.makeCylinder(r, h, App.Vector(X_A, y, THRU))
    e2 = Part.makeCylinder(r, h, App.Vector(X_B, y, THRU))
    return box.fuse([e1, e2])


def build():
    if DOC in App.listDocuments():
        App.closeDocument(DOC)
    doc = App.newDocument(DOC)

    blank = doc.addObject("Part::Box", "Blank")
    blank.Length, blank.Width, blank.Height = STOCK_X, STOCK_Y, STOCK_Z

    vc = doc.addObject("Part::Feature", "V_Chamfer_Cuts")
    vc.Shape = Part.makeCompound([v_cut(y) for y in LINES])
    sc = doc.addObject("Part::Feature", "Slot_Cuts")
    sc.Shape = Part.makeCompound([slot_cut(y) for y in LINES])

    panel = doc.addObject("Part::Feature", "SlatPanel")
    panel.Shape = blank.Shape.cut(vc.Shape.fuse(sc.Shape)).removeSplitter()

    # Gap centrelines on the top face: the base geometry for both CAM engrave ops.
    lines = []
    for i, y in enumerate(LINES):
        w = Draft.make_wire([App.Vector(X_A, y, STOCK_Z), App.Vector(X_B, y, STOCK_Z)])
        w.Label = f"GapLine{i + 1}"
        lines.append(w)
    grp = doc.addObject("App::DocumentObjectGroup", "GapCentrelines")
    grp.Group = lines

    for o in (blank, vc, sc):
        if o.ViewObject:
            o.ViewObject.Visibility = False
    doc.recompute()
    return doc


if __name__ == "__main__" or True:
    d = build()
    print("lines", [round(y, 3) for y in LINES], "V depth", V_DEPTH)

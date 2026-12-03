# Parametric bread box. Units: mm.
#   FreeCADCmd.exe breadbox.py          builds, checks and saves .FCStd + .step
#   FreeCAD.exe breadbox_render.py      applies colors, re-exports STEP, saves PNG
#
# Axes: X = width (left to right), Y = depth (front to back), Z = height.
# The carcass front edge is at Y = 0; the drawer front projects into -Y.

import math
import os

import FreeCAD as App
import Import
import Part
from FreeCAD import Placement, Rotation, Vector as V

OUT_DIR = r"D:\projects\breadbox"
DOC_NAME = "BreadBox"

# --- Carcass ---
WIDTH = 420.0
DEPTH = 270.0
HEIGHT = 360.0
WALL = 12.0
BAY_HEIGHT = 90.0          # floor of carcass up to underside of shelf (includes base)
TOP_RADIUS = 150.0         # quarter-round on the front-top corner of the sides

# --- Tambour ---
SLAT_COUNT = 25
SLAT_WIDTH = 12.0
SLAT_THICK = 8.0
SLAT_GAP = 1.0
SLAT_TENON = 4.0           # slat end engaged in each side groove
GROOVE_WIDTH = 10.0
GROOVE_DEPTH = 5.0
GROOVE_TOP_GAP = 1.0       # groove to underside of top panel
GROOVE_BACK_END = 250.0    # Y where the storage run of the groove stops
HANDLE_LENGTH = 120.0
HANDLE_DIA = 8.0
HANDLE_POST_DIA = 6.0
HANDLE_CENTERS = 90.0
HANDLE_STANDOFF = 10.0     # slat face to bar centerline

# --- Drawer ---
DRAWER_W = 394.0
DRAWER_D = 250.0
DRAWER_H = 74.0
DRAWER_WALL = 6.0
DRAWER_BOTTOM = 6.0
FRONT_W = 410.0
FRONT_H = 84.0
FRONT_T = 15.0
PULL_LENGTH = 140.0
PULL_DIA = 10.0
PULL_POST_DIA = 8.0
PULL_CENTERS = 110.0
PULL_STANDOFF = 25.0       # drawer face to bar centerline
DRAWER_OPEN = 0.0          # pull distance, e.g. 150 to show it open

# --- Slicing board (sits in a rabbet around the top of the drawer box) ---
RABBET_W = 3.0
BOARD_CLEAR = 0.5
BOARD_W = 387.0
BOARD_D = 243.0
BOARD_T = 18.0
SLOT_W = 6.0
SLOT_PITCH = 20.0
SLOT_END_MARGIN = 15.0     # solid rim at the front and back of the board

# --- Crumb tray ---
TRAY_W = 380.0
TRAY_D = 235.0
TRAY_H = 25.0
TRAY_WALL = 2.0
LIP_W = 80.0
LIP_REACH = 12.0           # flange folded inward from the tray front wall

# --- Colors ---
OAK = (0.80, 0.65, 0.42)
WALNUT = (0.36, 0.20, 0.10)
MAPLE = (0.93, 0.83, 0.65)
METAL = (0.62, 0.64, 0.66)
DARK_METAL = (0.22, 0.22, 0.24)

# --- Derived ---
INNER_W = WIDTH - 2 * WALL
INNER_D = DEPTH - WALL
SHELF_Z = BAY_HEIGHT
UPPER_FLOOR_Z = SHELF_Z + WALL
TOP_Z = HEIGHT - WALL
ARC_Z = HEIGHT - TOP_RADIUS
PATH_R = TOP_Z - GROOVE_TOP_GAP - GROOVE_WIDTH / 2 - ARC_Z
PATH_Y = TOP_RADIUS - PATH_R
PATH_RUN = ARC_Z - UPPER_FLOOR_Z
PATH_ARC = PATH_R * math.pi / 2
SLAT_LEN = INNER_W + 2 * SLAT_TENON
SLAT_PITCH = SLAT_WIDTH + SLAT_GAP
CENTER_X = WIDTH / 2


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl_x(length, dia, cx, y, z):
    return Part.makeCylinder(dia / 2, length, V(cx - length / 2, y, z), V(1, 0, 0))


def cyl_y(length, dia, x, y0, z):
    return Part.makeCylinder(dia / 2, length, V(x, y0, z), V(0, 1, 0))


def yz(y, z):
    return V(0, y, z)


def line(a, b):
    return Part.LineSegment(a, b).toShape()


def arc(cy, cz, r, a0, a1):
    """Arc in the YZ plane, angles measured from -Y toward +Z."""
    pts = [yz(cy - r * math.cos(a), cz + r * math.sin(a)) for a in (a0, (a0 + a1) / 2, a1)]
    return Part.Arc(*pts).toShape()


def side_profile():
    pts = [yz(0, 0), yz(DEPTH, 0), yz(DEPTH, HEIGHT), yz(TOP_RADIUS, HEIGHT)]
    edges = [line(a, b) for a, b in zip(pts, pts[1:])]
    edges.append(arc(TOP_RADIUS, ARC_Z, TOP_RADIUS, math.pi / 2, 0))
    edges.append(line(yz(0, ARC_Z), yz(0, 0)))
    return Part.Face(Part.Wire(Part.__sortEdges__(edges)))


def groove_profile():
    half = GROOVE_WIDTH / 2
    ro, ri = PATH_R + half, PATH_R - half
    yo, yi = PATH_Y - half, PATH_Y + half
    z_hi, z_lo = ARC_Z + ro, ARC_Z + ri
    edges = [
        line(yz(yo, UPPER_FLOOR_Z), yz(yi, UPPER_FLOOR_Z)),
        line(yz(yi, UPPER_FLOOR_Z), yz(yi, ARC_Z)),
        arc(TOP_RADIUS, ARC_Z, ri, 0, math.pi / 2),
        line(yz(TOP_RADIUS, z_lo), yz(GROOVE_BACK_END, z_lo)),
        line(yz(GROOVE_BACK_END, z_lo), yz(GROOVE_BACK_END, z_hi)),
        line(yz(GROOVE_BACK_END, z_hi), yz(TOP_RADIUS, z_hi)),
        arc(TOP_RADIUS, ARC_Z, ro, math.pi / 2, 0),
        line(yz(yo, ARC_Z), yz(yo, UPPER_FLOOR_Z)),
    ]
    return Part.Face(Part.Wire(Part.__sortEdges__(edges)))


def side_panel(x0, groove_x):
    body = side_profile().extrude(V(WALL, 0, 0))
    body.translate(V(x0, 0, 0))
    groove = groove_profile().extrude(V(GROOVE_DEPTH, 0, 0))
    groove.translate(V(groove_x, 0, 0))
    return body.cut(groove)


def path_point(s):
    """Point and tangent on the tambour centerline, s measured up from the shelf."""
    if s <= PATH_RUN:
        return PATH_Y, UPPER_FLOOR_Z + s, 0.0, 1.0
    if s <= PATH_RUN + PATH_ARC:
        a = (s - PATH_RUN) / PATH_R
        return (TOP_RADIUS - PATH_R * math.cos(a), ARC_Z + PATH_R * math.sin(a),
                math.sin(a), math.cos(a))
    return TOP_RADIUS + (s - PATH_RUN - PATH_ARC), ARC_Z + PATH_R, 1.0, 0.0


def slat(index):
    s = SLAT_GAP / 2 + SLAT_WIDTH / 2 + index * SLAT_PITCH
    y, z, ty, tz = path_point(s)
    shape = Part.makeBox(SLAT_LEN, SLAT_WIDTH, SLAT_THICK,
                         V(-SLAT_LEN / 2, -SLAT_WIDTH / 2, -SLAT_THICK / 2))
    angle = math.degrees(math.atan2(tz, ty))
    shape.Placement = Placement(V(CENTER_X, y, z), Rotation(V(1, 0, 0), angle))
    return shape


def tambour_handle():
    z = path_point(SLAT_GAP / 2 + SLAT_WIDTH / 2)[1]
    face_y = PATH_Y - SLAT_THICK / 2
    bar_y = face_y - HANDLE_STANDOFF
    shape = cyl_x(HANDLE_LENGTH, HANDLE_DIA, CENTER_X, bar_y, z)
    for x in (CENTER_X - HANDLE_CENTERS / 2, CENTER_X + HANDLE_CENTERS / 2):
        shape = shape.fuse(cyl_y(HANDLE_STANDOFF, HANDLE_POST_DIA, x, bar_y, z))
    return shape.removeSplitter()


def drawer_parts():
    x0 = CENTER_X - DRAWER_W / 2
    x1 = x0 + DRAWER_W
    z0 = BAY_HEIGHT / 2 + WALL / 2 - DRAWER_H / 2
    z1 = z0 + DRAWER_H
    floor_z = z0 + DRAWER_BOTTOM
    ledge_z = z1 - BOARD_T

    drawer = box(x0, 0, z0, x1, DRAWER_D, z1)
    drawer = drawer.cut(box(x0 + DRAWER_WALL, DRAWER_WALL, floor_z,
                            x1 - DRAWER_WALL, DRAWER_D - DRAWER_WALL, z1))
    drawer = drawer.cut(box(x0 + RABBET_W, RABBET_W, ledge_z,
                            x1 - RABBET_W, DRAWER_D - RABBET_W, z1))

    front_z0 = (z0 + z1) / 2 - FRONT_H / 2
    front = box(CENTER_X - FRONT_W / 2, -FRONT_T, front_z0,
                CENTER_X + FRONT_W / 2, 0, front_z0 + FRONT_H)

    mid_z = (z0 + z1) / 2
    bar_y = -FRONT_T - PULL_STANDOFF
    pull = cyl_x(PULL_LENGTH, PULL_DIA, CENTER_X, bar_y, mid_z)
    for x in (CENTER_X - PULL_CENTERS / 2, CENTER_X + PULL_CENTERS / 2):
        pull = pull.fuse(cyl_y(PULL_STANDOFF, PULL_POST_DIA, x, bar_y, mid_z))
    pull = pull.removeSplitter()

    by0 = DRAWER_D / 2 - BOARD_D / 2
    board = box(CENTER_X - BOARD_W / 2, by0, ledge_z,
                CENTER_X + BOARD_W / 2, by0 + BOARD_D, z1)
    slot_count = int((BOARD_W - 2 * SLOT_END_MARGIN - SLOT_W) // SLOT_PITCH) + 1
    span = (slot_count - 1) * SLOT_PITCH + SLOT_W
    sx = CENTER_X - span / 2
    slots = [box(sx + i * SLOT_PITCH, by0 + SLOT_END_MARGIN, ledge_z - 1,
                 sx + i * SLOT_PITCH + SLOT_W, by0 + BOARD_D - SLOT_END_MARGIN, z1 + 1)
             for i in range(slot_count)]
    board = board.cut(Part.makeCompound(slots))

    ty0 = DRAWER_D / 2 - TRAY_D / 2
    tx0 = CENTER_X - TRAY_W / 2
    tray = box(tx0, ty0, floor_z, tx0 + TRAY_W, ty0 + TRAY_D, floor_z + TRAY_H)
    tray = tray.cut(box(tx0 + TRAY_WALL, ty0 + TRAY_WALL, floor_z + TRAY_WALL,
                        tx0 + TRAY_W - TRAY_WALL, ty0 + TRAY_D - TRAY_WALL,
                        floor_z + TRAY_H + 1))
    lip = box(CENTER_X - LIP_W / 2, ty0, floor_z + TRAY_H - TRAY_WALL,
              CENTER_X + LIP_W / 2, ty0 + TRAY_WALL + LIP_REACH, floor_z + TRAY_H)
    tray = tray.fuse(lip).removeSplitter()

    return [("DrawerBox", drawer, OAK), ("DrawerFront", front, OAK),
            ("DrawerPull", pull, DARK_METAL), ("SlicingBoard", board, MAPLE),
            ("CrumbTray", tray, METAL)]


def add_part(doc, group, name, shape, color):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.addProperty("App::PropertyColor", "DesignColor", "Appearance",
                    "Applied to the view by breadbox_render.py")
    obj.DesignColor = color
    group.addObject(obj)
    return obj


def add_group(doc, name, parent=None):
    group = doc.addObject("App::DocumentObjectGroup", name)
    if parent:
        parent.addObject(group)
    return group


def check_parts(parts):
    problems = []
    for obj in parts:
        shape = obj.Shape
        if not shape.isValid() or len(shape.Solids) != 1 or shape.Volume <= 0:
            problems.append("%s: valid=%s solids=%d volume=%.1f" % (
                obj.Name, shape.isValid(), len(shape.Solids), shape.Volume))
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            if not a.Shape.BoundBox.intersect(b.Shape.BoundBox):
                continue
            volume = a.Shape.common(b.Shape).Volume
            if volume > 1e-6:
                problems.append("overlap %s / %s: %.3f mm3" % (a.Name, b.Name, volume))
    return problems


def build():
    if App.listDocuments().get(DOC_NAME):
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    parts = []

    carcass = add_group(doc, "Carcass")
    door = add_group(doc, "RollTop")
    slats = add_group(doc, "Slats", door)
    drawer = add_group(doc, "Drawer")

    x1, x2 = WALL, WIDTH - WALL
    panels = [
        ("SideLeft", side_panel(0, WALL - GROOVE_DEPTH)),
        ("SideRight", side_panel(WIDTH - WALL, WIDTH - WALL)),
        ("Base", box(x1, 0, 0, x2, INNER_D, WALL)),
        ("Shelf", box(x1, 0, SHELF_Z, x2, INNER_D, UPPER_FLOOR_Z)),
        ("Back", box(x1, INNER_D, WALL, x2, DEPTH, HEIGHT)),
        ("Top", box(x1, TOP_RADIUS, TOP_Z, x2, INNER_D, HEIGHT)),
    ]
    for name, shape in panels:
        parts.append(add_part(doc, carcass, name, shape, OAK))

    for i in range(SLAT_COUNT):
        parts.append(add_part(doc, slats, "Slat%02d" % (i + 1), slat(i), WALNUT))
    parts.append(add_part(doc, door, "TambourHandle", tambour_handle(), DARK_METAL))

    for name, shape, color in drawer_parts():
        shape.translate(V(0, -DRAWER_OPEN, 0))
        parts.append(add_part(doc, drawer, name, shape, color))

    doc.recompute()
    problems = check_parts(parts)

    fcstd = os.path.join(OUT_DIR, DOC_NAME + ".FCStd")
    step = os.path.join(OUT_DIR, DOC_NAME + ".step")
    doc.saveAs(fcstd)
    Import.export(parts, step)

    bb = Part.makeCompound([p.Shape for p in parts]).BoundBox
    print("parts: %d" % len(parts))
    print("overall: %.1f x %.1f x %.1f (X %.1f..%.1f, Y %.1f..%.1f, Z %.1f..%.1f)" % (
        bb.XLength, bb.YLength, bb.ZLength, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
    print("upper compartment height: %.1f" % (TOP_Z - UPPER_FLOOR_Z))
    print("track: R=%.1f, centerline Y=%.1f, length=%.1f" % (PATH_R, PATH_Y, PATH_RUN + PATH_ARC))
    print("tambour run: %.1f, last slat top at Y=%.1f" % (
        SLAT_COUNT * SLAT_PITCH, path_point(SLAT_COUNT * SLAT_PITCH)[0]))
    print("saved: %s, %s" % (fcstd, step))
    print("problems: %d" % len(problems))
    for problem in problems:
        print("  " + problem)


build()

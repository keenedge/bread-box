# Side sections of the bread box, closed and open, as PNGs (matplotlib, runs in freecadcmd).
#   freecadcmd -c "exec(open(r'D:\projects\breadbox\design_changes\render_section.py').read())"
import FreeCAD as App, Part
from FreeCAD import Vector as V
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path

import os
for ROOT in (r"C:\projects\bread-box", r"D:\projects\breadbox", r"D:\projects\bread-box",
             os.environ.get("BREADBOX_ROOT", "")):
    if ROOT and os.path.exists(os.path.join(ROOT, "BreadBox_param_v2.FCStd")):
        break
OUT = os.path.join(ROOT, "BreadBox_param_v2_section_%s.png")
doc = App.openDocument(os.path.join(ROOT, "BreadBox_param_v2.FCStd"))
dims = doc.getObjectsByLabel("Dims")[0]
COL = {"SideLeft": "#e8d9b8", "Back": "#b08850", "Top": "#b08850", "Shelf": "#b08850", "Slats": "#5a3a22",
       "DrawerFront": "#c9a36a", "DrawerSideL": "#d8bb85", "DrawerBack": "#c9a36a", "DrawerBottom": "#c9a36a",
       "TailClip": "#7a7f8c", "SlicingBoard": "#e0c48a", "CrumbTray": "#9aa3ad", "TambourHandle": "#333",
       "DrawerPull": "#333"}


def patch(shape, x, color, ax, z=1):
    wires = shape.slice(V(1, 0, 0), x)
    if not wires:
        return
    verts, codes = [], []
    for w in wires:
        pts = [(p.y, p.z) for p in w.discretize(Deflection=0.05)]
        verts += pts + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="#222", lw=0.4, zorder=z))


for tag, door in (("closed", 0.0), ("open", 1.0)):
    dims.DoorOpen = door
    doc.recompute()
    fig, ax = plt.subplots(figsize=(9, 9))
    xs = 10.0                      # through the groove in the left side
    xc = dims.CenterX.Value + 1.0  # middle of the box
    patch(doc.getObjectsByLabel("SideLeft")[0].Shape, xs, COL["SideLeft"], ax, 0)
    for lab in ("Back", "Top", "Shelf", "DrawerFront", "DrawerBack", "DrawerBottom", "SlicingBoard",
                "CrumbTray", "TambourHandle", "DrawerPull"):
        patch(doc.getObjectsByLabel(lab)[0].Shape, xc, COL[lab], ax, 2)
    patch(doc.getObjectsByLabel("DrawerSideL")[0].Shape, dims.DrawerX.Value + 6, COL["DrawerSideL"], ax, 1)
    patch(doc.getObjectsByLabel("Slats")[0].Shape, xc, COL["Slats"], ax, 3)
    W, D, H = dims.Width.Value, dims.Depth.Value, dims.Height.Value
    ax.set_xlim(-dims.DrawerOpen.Value - 40, D + 20)
    ax.set_ylim(-15, H + 20)
    ax.set_aspect("equal")
    ax.set_xlabel("Y, front to back (mm)"); ax.set_ylabel("Z (mm)")
    ax.set_title("Lid %s, drawer out %.0f mm  |  box %.1f W x %.1f D x %.1f H mm, %d slats"
                 % (tag, dims.DrawerOpen.Value, W, D, H, dims.SlatCount), fontsize=10)
    ax.grid(True, lw=0.3, alpha=0.4)
    fig.savefig(OUT % tag, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT % tag)
dims.DoorOpen = 0.0
doc.recompute()

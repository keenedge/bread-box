# Cut list and glue-up panel plan for the bread box in 12 mm laminated ash.
# Sizes are the finished parts of BreadBox_param_v2 at 12 mm, resized to a 330 x 180 x 180 chamber (read from the model on 2026-12-03).
# The CNC parts are cut from three blanks (see cam\README_CAM.txt); each blank is one edge-glued
# panel, with trim on every edge. Slats and tongues are cut on the table saw from a fourth panel.
#   python cutlist_ash.py   ->  cutlist_ash.csv, cutlist_ash.md, cutlist_ash_panels.svg

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4
PANEL_T = 12.0          # finished panel thickness
TRIM = 6.35             # 1/4" trim on each edge of a glue-up (matches cutlist_ash_boards.py)
KERF = 3.175            # 1/8" saw kerf
WASTE = 0.20            # defects and glue-line jointing
MAX_L = 48 * IN

# name, qty, finished length (along grain), width, thickness, grain note, panel
PARTS = [
    ("SideLeft", 1, 294.0, 200.0, 12.0, "vertical, along the 294 height", "P1a"),
    ("SideRight", 1, 294.0, 200.0, 12.0, "vertical, along the 294 height", "P1a"),
    ("Back", 1, 287.4, 330.0, 12.0, "vertical, parallel to the sides (not the long side)", "P1b"),
    ("Shelf", 1, 342.0, 194.0, 12.0, "left to right, along 342", "P1b"),
    ("Top", 1, 342.0, 100.0, 12.0, "left to right, along 342", "P1b"),
    ("DrawerFront", 1, 326.0, 88.0, 12.0, "left to right, along 326", "P2a"),
    ("DrawerBack", 1, 308.0, 88.0, 12.0, "left to right, along 308", "P2a"),
    ("DrawerSideL", 1, 174.0, 88.0, 12.0, "front to back, along 174", "P2a"),
    ("DrawerSideR", 1, 174.0, 88.0, 12.0, "front to back, along 174", "P2a"),
    ("SlicingBoard", 1, 155.0, 301.0, 12.0, "along the slots (155, not the long side)", "P2b"),
    ("DrawerBottom", 1, 308.0, 162.0, 6.35, "side to side, along 308", "P3"),
    ("Slat", 18, 338.0, 12.0, 8.0, "along the slat (338)", "P4"),
    ("Tongue", 36, 20.0, 8.0, 6.0, "along the slat (20)", "P4"),
]

THICKNESS = {
    12.0: "12 mm panel as is",
    6.35: "glue up at 12 mm and plane to 6.35 (1/4\"), or resaw",
    8.0: "rip 9 mm strips from the 12 mm panel, plane to 8; the 12 mm panel thickness is the slat width",
    6.0: "rip 6 mm strips from the 12 mm panel, plane the 12 mm face to 8, crosscut at 20",
}

# Panels. P1-P3 are the CNC blanks (finished, flattened size = blank), P4 is for the table saw.
PANELS = [
    ("P1a", "Box sides blank (J12_BoxSides)", 624.0, 224.0, 12.0, "SideLeft, SideRight"),
    ("P1b", "Box back, shelf and top blank (J12_BoxBackTop)", 665.4, 354.0, 12.0, "Back, Shelf, Top"),
    ("P2a", "Drawer blank (J12_Drawer)", 536.0, 212.0, 12.0, "DrawerFront, DrawerBack, DrawerSideL, DrawerSideR"),
    ("P2b", "Slicing board blank (J12_SlicingBoard)", 179.0, 325.0, 12.0, "SlicingBoard (grain along X, the short side)"),
    ("P3", "Drawer bottom blank (J6_DrawerBottom)", 332.0, 186.0, 6.35, "DrawerBottom"),
]
SLAT_L = 338.0
SLAT_STRIPS = 20       # 18 + 2 spare
SLAT_RIP = 9.0
TONGUE_STRIPS = 3      # 6 mm wide; 14 tongues per strip
TONGUE_RIP = 6.0


def panels():
    out = []
    for pid, title, length, width, t, yields in PANELS:
        out.append(dict(id=pid, title=title, nest_l=length, nest_w=width, t=t, yields=yields))
    length = SLAT_L
    width = SLAT_STRIPS * SLAT_RIP + TONGUE_STRIPS * TONGUE_RIP + KERF * (SLAT_STRIPS + TONGUE_STRIPS - 1)
    out.append(dict(id="P4", title="Slats and tongue strips (table saw)", nest_l=length, nest_w=width, t=12.0,
                    yields="%d strips %g x 9 -> slats %g x 12 x 8 (%d + 2 spare); %d strips %g x 6 -> %d tongues 20 x 8 x 6" % (
                        SLAT_STRIPS, length, length, SLAT_STRIPS - 2, TONGUE_STRIPS, length, TONGUE_STRIPS * int(length // (20 + KERF)))))
    for p in out:
        p["rough_l"], p["rough_w"] = p["nest_l"] + 2 * TRIM, p["nest_w"] + 2 * TRIM
        assert p["rough_l"] <= MAX_L, p["id"]
    return out


def bf(l_mm, w_mm, t_in):
    return (l_mm / IN) * (w_mm / IN) * t_in / 144.0


def fmt_in(mm):
    return "%.2f" % (mm / IN)


def main():
    plan = panels()
    net = sum(q * bf(L, W, T / IN) for _, q, L, W, T, _, _ in PARTS)
    area = sum((p["rough_l"] / IN) * (p["rough_w"] / IN) for p in plan) / 144.0    # sq ft
    panel_bf = sum(bf(p["rough_l"], p["rough_w"], PANEL_T / IN) for p in plan)      # all glued at 12 mm
    buy_44 = area * 1.0 * (1 + WASTE)              # 4/4 rough planed to 12 mm
    buy_54 = area / 2 * 1.25 * (1 + WASTE)         # 5/4 rough resawn into two 12 mm boards
    buy_s2s = panel_bf * (1 + WASTE)               # surfaced 1/2" billed on actual thickness

    with open(os.path.join(HERE, "cutlist_ash.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Part", "Qty", "Length mm", "Width mm", "Thickness mm", "Length in", "Width in",
                    "Thickness in", "Grain", "Panel", "Stock"])
        for name, q, L, W, T, grain, src in PARTS:
            w.writerow([name, q, L, W, T, fmt_in(L), fmt_in(W), "%.3f" % (T / IN), grain, src, THICKNESS[T]])
        w.writerow([])
        w.writerow(["Panel", "Title", "Rough length mm", "Rough width mm", "Rough length in", "Rough width in",
                    "Finished (blank) mm", "Yields"])
        for p in plan:
            w.writerow([p["id"], p["title"], round(p["rough_l"], 1), round(p["rough_w"], 1), fmt_in(p["rough_l"]),
                        fmt_in(p["rough_w"]), "%.0f x %.0f x %g" % (p["nest_l"], p["nest_w"], p["t"]), p["yields"]])

    lines = ["# Bread box cut list - 12 mm laminated ash", "",
             "Finished sizes are from BreadBox_param_v2 at 12 mm, 330 x 180 x 180 chamber (2026-12-03). Grain runs along the length of",
             "every part; on the CNC blanks it runs along the blank's long side (X). Panels are edge-glued, at most",
             "48\" long and at most 14.5\" wide (one pass on a 15\" planer), with 1/4\" trim on each edge. P1a-P3 finish to the CNC blank sizes in cam\\README_CAM.txt.", "",
             "## Parts", "",
             "| Part | Qty | L x W x T (mm) | L x W x T (in) | Grain | Panel |", "|---|---|---|---|---|---|"]
    for name, q, L, W, T, grain, src in PARTS:
        lines.append("| %s | %d | %g x %g x %g | %s x %s x %.3f | %s | %s |" % (
            name, q, L, W, T, fmt_in(L), fmt_in(W), T / IN, grain, src))
    lines += ["", "Not wood: crumb tray (sheet metal), drawer pull and tambour handle (round bar, 10 and 8 mm).", "",
              "## Thickness", ""]
    for t, text in sorted(THICKNESS.items()):
        lines.append("- %g mm parts: %s" % (t, text))
    lines += ["", "## Panels", "",
              "| Panel | For | Rough L x W (in) | Rough L x W (mm) | Finished (mm) | Yields |", "|---|---|---|---|---|---|"]
    for p in plan:
        lines.append("| %s | %s | %s x %s | %.0f x %.0f | %.0f x %.0f x %g | %s |" % (
            p["id"], p["title"], fmt_in(p["rough_l"]), fmt_in(p["rough_w"]), p["rough_l"], p["rough_w"],
            p["nest_l"], p["nest_w"], p["t"], p["yields"]))
    lines += ["", "## Board feet", "",
              "| | bf |", "|---|---|",
              "| Finished parts, net (bounding blocks at model thickness) | %.2f |" % net,
              "| Panels glued at 12 mm (%.2f sq ft of panel) | %.2f |" % (area, panel_bf),
              "| **Buy: 4/4 rough, planed to 12 mm, +20%%** | **%.1f** |" % buy_44,
              "| Buy: 5/4 rough resawn into two 12 mm boards, +20%% | %.1f |" % buy_54,
              "| Buy: surfaced 1/2\" billed on actual thickness, +20%% | %.1f |" % buy_s2s, "",
              "Assumptions: 1 bf = 144 cubic inches at nominal thickness; 4/4 rough is billed as 1\" thick and planed",
              "down to 12 mm; 20% extra for defects, jointing glue lines and planer snipe. P3 (the drawer bottom) is",
              "counted as a 12 mm glue-up planed to 6.35. 5/4 rough (about 32 mm) resaws into two 12 mm boards;",
              "4/4 cannot. Surfaced 1/2\" stock planes to 12 mm.", ""]
    with open(os.path.join(HERE, "cutlist_ash.md"), "w") as f:
        f.write("\n".join(lines))
    svg(plan)
    return net, area, panel_bf, buy_44, buy_54, buy_s2s, plan


def svg(plan):
    scale = 0.25
    gap = 30
    x = gap
    shapes = []
    height = 0
    for p in plan:
        L, W = p["rough_l"] * scale, p["rough_w"] * scale
        y = gap + 20
        shapes.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#f3e3c3" stroke="#8a6d3b"/>' % (x, y, L, W))
        shapes.append('<text x="%.1f" y="%.1f" font-size="12">%s %s x %s in</text>' % (
            x, y - 6, p["id"], fmt_in(p["rough_l"]), fmt_in(p["rough_w"])))
        shapes.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#6b4f23" stroke-dasharray="4 3"/>' % (
            x + TRIM * scale, y + TRIM * scale, p["nest_l"] * scale, p["nest_w"] * scale))
        words, line, rows = p["yields"].split(", "), "", []
        for wd in words:
            if len(line) + len(wd) > max(10, int(L / 6)):
                rows.append(line)
                line = ""
            line += (", " if line else "") + wd
        rows.append(line)
        for k, r in enumerate(rows):
            shapes.append('<text x="%.1f" y="%.1f" font-size="10">%s</text>' % (x + 6, y + 20 + 12 * k, r))
        x += L + gap
        height = max(height, W + 2 * gap + 20)
    body = "\n".join(shapes)
    note = ('<text x="%d" y="%.1f" font-size="12">Grain runs left to right in every panel. Dashed: finished blank. '
            'Scale 1:4 (mm).</text>' % (gap, height + 10))
    with open(os.path.join(HERE, "cutlist_ash_panels.svg"), "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" font-family="sans-serif">\n'
                '<rect width="100%%" height="100%%" fill="white"/>\n%s\n%s\n</svg>\n' % (x, height + 30, body, note))


if __name__ == "__main__":
    net, area, pbf, b44, b54, s2s, plan = main()
    print("net bf %.2f  panel area %.2f sq ft  panels at 12 mm %.2f bf" % (net, area, pbf))
    print("buy 4/4 rough %.1f bf   5/4 resawn %.1f bf   S2S 1/2 %.1f bf" % (b44, b54, s2s))
    for p in plan:
        print(p["id"], p["title"], "rough %s x %s in" % (fmt_in(p["rough_l"]), fmt_in(p["rough_w"])),
              "finished %.0f x %.0f" % (p["nest_l"], p["nest_w"]), p["yields"])

# Cut list and glue-up panel plan for the bread box in 12 mm laminated ash.
# Sizes are the finished parts of BreadBox_param_v2 at 12 mm: 381.5 x 249.2 x 332.5 outside (branch fit-glued-panels, 2026-12-10),
# 8.4 mm tambour groove, 19 plain 7 x 12 slats on canvas, stored flat under the Top when open.
# The CNC parts are cut from six blanks (see cam\README_CAM.txt); each blank is one edge-glued
# panel, with trim on every edge. The slats are cut on the CNC too, from board D planed to 7 mm, one of
# two ways: loose strips (J7_SlatStrips) or a canvas-backed mat V-grooved into slats (J7_SlatMat).
#   python cutlist_ash.py   ->  cutlist_ash.csv, cutlist_ash.md  (the drawing is panels_layout.svg)

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4
PANEL_T = 12.0          # finished panel thickness
TRIM = 6.35             # 1/4" trim on each long edge of a glue-up (matches cutlist_ash_boards.py)
END = 2 * IN            # 2" spare at each end of a crosscut (cutlist_ash_boards.py LEN_ADD)
KERF = 3.175            # 1/8" saw kerf
WASTE = 0.20            # defects and glue-line jointing
MAX_L = 48 * IN

# name, qty, finished length (along grain), width, thickness, grain note, panel
PARTS = [
    ("SideLeft", 1, 332.5, 249.2, 12.0, "vertical, along the 332 height", "P1a"),
    ("SideRight", 1, 332.5, 249.2, 12.0, "vertical, along the 332 height", "P1a"),
    ("Back", 1, 369.5, 325.9, 12.0, "left to right, along 370 (ends rabbeted to a 6.6 mm lip into the sides)", "P1b"),
    ("Top", 1, 369.5, 199.2, 12.0, "left to right, along 370", "P1b"),
    ("Shelf", 1, 369.5, 243.2, 12.0, "left to right, along 370", "P1c"),
    ("DrawerFront", 1, 353.5, 88.0, 12.0, "left to right, along 354", "P2a"),
    ("DrawerBack", 1, 335.5, 88.0, 12.0, "left to right, along 336", "P2a"),
    ("DrawerSideL", 1, 223.2, 88.0, 12.0, "front to back, along 223", "P2a"),
    ("DrawerSideR", 1, 223.2, 88.0, 12.0, "front to back, along 223", "P2a"),
    ("SlicingBoard", 1, 328.5, 204.2, 12.0, "front to back, along the slots (204)", "P2b"),
    ("DrawerBottom", 1, 335.5, 211.2, 6.35, "side to side, along 336", "P3"),
    ("Slat", 19, 365.5, 12.0, 7.0, "along the slat (366)", "P4 or P5"),
]

THICKNESS = {
    12.0: "12 mm panel as is",
    6.35: "glue up at 12 mm and plane to 6.35 (1/4\"), or resaw",
    7.0: "board D planed to 7 mm; the CNC cuts the 12 mm slat width (J7_SlatStrips or J7_SlatMat)",
}

# Panels. P1-P3 are glued CNC blanks (finished, flattened size = blank). P4 and P5 are the two slat
# methods; make one of them. P4 is not glued: 6 pieces of board D, each one J7_SlatStrips blank.
# 2026-12-10: these panels are ALREADY glued and planed; sizes are Max's measurements (length along the
# grain x width, inches), not blanks to make.
PANELS = [
    ("P1a", "Box sides panel (J12_BoxSides)", 31.5 * 25.4, 11.5 * 25.4, 12.0, "SideLeft, SideRight"),
    ("P1b", "Box back and top panel (J12_BoxBackTop)", 31.5 * 25.4, 14.5 * 25.4, 12.0, "Back, Top"),
    ("P1c", "Shelf panel (J12_Shelf)", 18.5 * 25.4, 10.5 * 25.4, 12.0, "Shelf"),
    ("P2a", "Drawer panel (J12_Drawer)", 27.0 * 25.4, 11.5 * 25.4, 12.0, "DrawerFront, DrawerBack, DrawerSideL, DrawerSideR"),
    ("P2b", "Slicing board panel (J12_SlicingBoard)", 12.0 * 25.4, 14.5 * 25.4, 12.0, "SlicingBoard (grain along X, along the slots)"),
    ("P3", "Drawer bottom panel (J6_DrawerBottom)", 18.0 * 25.4, 11.0 * 25.4, 6.35, "DrawerBottom"),
]
SLAT_BLANK = (389.5, 104.0, 7.0)      # J7_SlatStrips: 4 strips per blank
SLAT_RUNS = 5                         # 20 strips: 19 + 1 spare
MAT_BLANK = (389.5, 252.0, 7.0)       # J7_SlatMat wood (canvas 1 mm under it: stock 8.0 in the CAM)


def panels():
    out = []
    for pid, title, length, width, t, yields in PANELS:
        out.append(dict(id=pid, title=title, nest_l=length, nest_w=width, t=t, yields=yields, done=True))
    l, w, t = SLAT_BLANK
    out.append(dict(id="P4", title="Slat strip blanks, method B (J7_SlatStrips, run %d times)" % SLAT_RUNS,
                    nest_l=l, nest_w=w, t=t, n=SLAT_RUNS, glued=False,
                    yields="%d pieces of board D, each 4 strips 366 x 12 x 7 -> %d strips (19 + %d spare)" % (
                        SLAT_RUNS, 4 * SLAT_RUNS, 4 * SLAT_RUNS - 19)))
    l, w, t = MAT_BLANK
    out.append(dict(id="P5", title="Slat mat blank, method A (J7_SlatMat), canvas glued under it",
                    nest_l=l, nest_w=w, t=t,
                    yields="19 slats 366 x 12 x 7 on canvas, V-grooved apart (3 strips of board D glued up)"))
    for p in out:
        # P4 pieces are cut from board D after it is planed to 7 mm (no snipe allowance needed): blank + 3/4"
        # P1a-P3 are already glued and planed: the measured panel is the CNC blank, nothing is trimmed
        p["rough_l"] = p["nest_l"] + (0 if p.get("done") else 0.75 * IN if p["id"] == "P4" else 2 * END)
        p["rough_w"] = p["nest_w"] + (0 if p.get("done") or p.get("glued") is False else 2 * TRIM)
        assert p["rough_l"] <= MAX_L, p["id"]
    return out


def bf(l_mm, w_mm, t_in):
    return (l_mm / IN) * (w_mm / IN) * t_in / 144.0


def fmt_in(mm):
    return "%.2f" % (mm / IN)


def main():
    plan = panels()
    net = sum(q * bf(L, W, T / IN) for _, q, L, W, T, _, _ in PARTS)
    # only one slat method is made: count P4 (the larger of the two in board area, x its runs)
    used = [p for p in plan if p["id"] != "P5"]
    area = sum(p.get("n", 1) * (p["rough_l"] / IN) * (p["rough_w"] / IN) for p in used) / 144.0    # sq ft
    panel_bf = sum(p.get("n", 1) * bf(p["rough_l"], p["rough_w"], PANEL_T / IN) for p in used)      # at 12 mm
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
             "Finished sizes are from BreadBox_param_v2 at 12 mm: 381.5 x 249.2 x 332.5 outside (fit-glued-panels, 2026-12-10, sized to Max's glued panels). Grain runs along the length of",
             "every part; on the CNC blanks it runs along the blank's long side (X). Panels are edge-glued, at most",
             "48\" long and at most 14.5\" wide. P1a-P3 are ALREADY glued and planed (Max's measured sizes below); each one goes on the CNC as it is,",
             "untrimmed, with the parts centred on it (3/8\" between parts, at least 3/8\" to the long edges and 1\" to the ends).",
             "The slats come from board D planed to 7 mm, by ONE of two CNC methods: P4 (loose strips, J7_SlatStrips, run 5 times)",
             "or P5 (a glued-up mat with canvas under it, J7_SlatMat). Board feet below count P4.", "",
             "## Parts", "",
             "| Part | Qty | L x W x T (mm) | L x W x T (in) | Grain | Panel |", "|---|---|---|---|---|---|"]
    for name, q, L, W, T, grain, src in PARTS:
        lines.append("| %s | %d | %g x %g x %g | %s x %s x %.3f | %s | %s |" % (
            name, q, L, W, T, fmt_in(L), fmt_in(W), T / IN, grain, src))
    lines += ["", "Not wood: crumb tray (sheet metal), drawer pull and tambour handle (round bar, 10 and 8 mm),",
              "tambour canvas (about 1 mm cotton duck or linen: 336 x 228 mm for method B, glued to the back of the slats",
              "15 mm in from each end; for method A, the whole 390 x 252 mat, cut back 15 mm from each slat end after).", "",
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
              "counted as a 12 mm glue-up planed to 6.35, the slat blanks as 12 mm planed to 7.",
              "5/4 rough (about 32 mm) resaws into two 12 mm boards;",
              "4/4 cannot. Surfaced 1/2\" stock planes to 12 mm.", ""]
    with open(os.path.join(HERE, "cutlist_ash.md"), "w") as f:
        f.write("\n".join(lines))
    return net, area, panel_bf, buy_44, buy_54, buy_s2s, plan


if __name__ == "__main__":
    net, area, pbf, b44, b54, s2s, plan = main()
    print("net bf %.2f  panel area %.2f sq ft  panels at 12 mm %.2f bf" % (net, area, pbf))
    print("buy 4/4 rough %.1f bf   5/4 resawn %.1f bf   S2S 1/2 %.1f bf" % (b44, b54, s2s))
    for p in plan:
        print(p["id"], p["title"], "rough %s x %s in" % (fmt_in(p["rough_l"]), fmt_in(p["rough_w"])),
              "finished %.0f x %.0f" % (p["nest_l"], p["nest_w"]), p["yields"])

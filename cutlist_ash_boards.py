# Breaks Max's four 4/4 ash boards down into the glue-up panels of cutlist_ash.md.
#   python cutlist_ash_boards.py  ->  cutlist_ash_boards.md, boards_layout.svg
# All sizes in inches. Panel sizes are the CNC blanks (finished) from cam\README_CAM.txt.

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4
KERF = 0.125
END_TRIM = 1.0          # off each end of every board (checks, rough ends)
STRAIGHTEN = 0.25       # straight-line rip, off each edge of every board
JOINT = 0.25            # lost per glue joint (both edges jointed)
EDGE_TRIM = 0.5         # total, off the two outer edges of a panel
LEN_ADD = 4.0           # crosscut length = finished length + at least 2" each end (snipe, checks)

BOARDS = {"A": 8.0, "B": 8.0, "C": 5.0, "D": 5.0}   # nominal width; all 9' (108") long
BOARD_L = 108.0

MAX_GLUED = 14.5       # glued width limit: one pass through Max's 15" planer

# id: (title, finished L, finished W, finished T). Every glued panel is at most MAX_GLUED wide.
PANELS = {
    "P1a": ("Box sides blank (J12_BoxSides)", 675.4 / IN, 231 / IN, "12 mm"),
    "P1b": ("Box back and top blank (J12_BoxBackTop)", 709.8 / IN, 354 / IN, "12 mm"),
    "P1c": ("Shelf blank (J12_Shelf)", 366 / IN, 225 / IN, "12 mm"),
    "P2a": ("Drawer blank (J12_Drawer)", 580.4 / IN, 249.4 / IN, "12 mm"),
    "P2b": ("Slicing board blank (J12_SlicingBoard)", 186 / IN, 325 / IN, "12 mm"),
    "P3": ("Drawer bottom blank (J6_DrawerBottom)", 332 / IN, 193 / IN, "6.35 mm"),
    "P4": ("Slat strip blanks, method B (J7_SlatStrips; 6 pieces, not glued)", 362 / IN, 104 / IN, "7 mm"),
    "P5": ("Slat mat blank, method A (J7_SlatMat; canvas glued under it)", 362 / IN, 264 / IN, "7 mm"),
}
PIDS = ["P1a", "P1b", "P1c", "P2a", "P2b", "P3", "P4", "P5"]
SLAT_PIECE = 15.0       # P4: board D is planed to 7 mm full length first, so no snipe allowance
SLAT_PIECES = 6


def usable(b):
    return BOARDS[b] - 2 * STRAIGHTEN


def halves(b):
    return (usable(b) - KERF) / 2


def cutlen(p):
    if p == "P4":
        return SLAT_PIECE
    return float(math.ceil(PANELS[p][1] + LEN_ADD))


# Crosscut plan: board -> list of (panel, rips). rips = list of (width, label).
# Strips 3.5-4.5" wide; labels give the glue order (alternate the growth rings strip to strip).
A2 = halves("A")
C1 = usable("C")
D1 = usable("D")
# Board D makes the slats, one of two ways (P4 or P5); the other boards make P1-P3.
PLAN = {
    "A": [("P1b", [(A2, "P1b-1"), (A2, "P1b-2")]),
          ("P1a", [(A2, "P1a-1"), (A2, "P1a-3")]),
          ("P2a", [(A2, "P2a-1"), (A2, "P2a-3")]),
          ("P2b", [(A2, "P2b-1"), (A2, "P2b-2")])],
    "B": [("P1b", [(A2, "P1b-3"), (A2, "P1c-3 (cut 19\" from it; 13\" left)")]),
          ("P1c", [(A2, "P1c-1"), (A2, "P1c-2")]),
          ("P3", [(A2, "P3-1"), (A2, "P3-2")]),
          ("P3", [(A2, "P3-3"), (A2, "spare")]),
          ("P2b", [(A2, "P2b-3"), (A2, "P2b-4")])],
    "C": [("P1a", [(C1, "P1a-2")]),
          ("P1b", [(4.13, "P1b-4 (rip to 4.13\")")]),
          ("P2a", [(C1, "P2a-2")])],
    # method B: plane D to 7 mm full length, then six 15" pieces, each one J7_SlatStrips blank
    "D": [("P4", [(D1, "P4-%d" % (k + 1))]) for k in range(SLAT_PIECES)],
}
# method A instead: three 19" pieces of D, glued edge to edge into the mat (P5-1..3)
PLAN_D_MAT = [("P5", [(D1, "P5-%d" % (k + 1))]) for k in range(3)]


def need_width(p, n):
    return PANELS[p][2] + EDGE_TRIM + JOINT * (n - 1)


def check():
    rows = {}
    for b, cuts in list(PLAN.items()) + [("D", PLAN_D_MAT)]:
        used = 2 * END_TRIM + sum(cutlen(p) + KERF for p, _ in cuts)
        assert used <= BOARD_L, b
        for p, rips in cuts:
            for w, lab in rips:
                q = lab.split("-")[0] if lab[:2] == "P1" or lab[:2] in ("P4", "P5") else p
                if lab.startswith(q):
                    rows.setdefault(q, []).append((b, w, lab))
    out = {}
    for p, strips in rows.items():
        have = sum(w for _, w, _ in strips)
        n = len(strips)
        if p == "P4":    # not glued: each piece is one blank
            need = PANELS[p][2]
            assert min(w for _, w, _ in strips) >= need, (p, "piece narrower than the blank")
            assert n * 4 >= 20 + 2, "not enough strips"
        else:
            need = need_width(p, n)
            assert have >= need, (p, have, need)
            assert have - JOINT * (n - 1) <= MAX_GLUED + 1e-6, (p, "too wide for the planer")
        out[p] = (strips, have, need)
    return out


def leftover(b, plan=None):
    used = 2 * END_TRIM + sum(cutlen(p) + KERF for p, _ in (plan or PLAN[b]))
    return BOARD_L - used


def md(widths):
    L = ["# Breaking down the four ash boards into panels", "",
         "Boards: A and B 8\" x 9', C and D 5\" x 9', all 4/4 rough (about 1\"). A, B and C make the box and",
         "drawer panels, planed to 12 mm (the drawer bottom to 6.35 mm). Board D makes the slats, planed to 7 mm,",
         "by ONE of two CNC methods (P4 loose strips or P5 canvas mat). Panels are the CNC blanks in",
         "cam\\README_CAM.txt; grain runs along the panel length (the blank's long side, X). Generated by",
         "cutlist_ash_boards.py (2026-12-04).", "",
         "Allowances: %g\" off each board end; a %g\" straight-line rip off each board edge (8\" -> %.2f\" usable,"
         " 5\" -> %.2f\"); crosscut length = finished length + at least 4\" (2\" spare at each end of the panel for planer snipe and end checks); %g\" lost per glue joint;"
         " %g\" edge trim per panel; %g\" kerf. The P4 slat pieces are cut 15\" from board D after it is planed to 7 mm."
         % (END_TRIM, STRAIGHTEN, usable("A"), usable("C"), JOINT, EDGE_TRIM, KERF), "",
         "## 1. Crosscut each board (in this order, from one end)", "",
         "| Board | Cuts | Left over |", "|---|---|---|"]
    for b in "ABCD":
        cuts = ", ".join("%g\" (%s)" % (cutlen(p), p) for p, _ in PLAN[b])
        L.append("| %s (%g\") | %s | %.0f\" x %g\" |" % (b, BOARDS[b], cuts, leftover(b), BOARDS[b]))
    L.append("| D, method A instead | %s | %.0f\" x %g\" |" % (
        ", ".join("%g\" (%s)" % (cutlen(p), p) for p, _ in PLAN_D_MAT), leftover("D", PLAN_D_MAT), BOARDS["D"]))
    L += ["", "Board D, method B: plane the whole board (or a 92\" length) to 7.0 mm FIRST, then crosscut the six",
          "15\" pieces: 15\" pieces are too short to plane without snipe at the slat ends.", "",
          "## 2. Rip the crosscut pieces", "",
          "Straight-line rip one edge, joint it, then rip to width. The 8\" pieces are ripped down the middle into"
          " two strips of about %.2f\" (keeps the glue-ups flat); the 5\" pieces stay one strip of about %.2f\"." % (A2, usable("C")), "",
          "| Board | Piece | Rip widths -> strip |", "|---|---|---|"]
    for b in "ABC":
        for p, rips in PLAN[b]:
            L.append("| %s | %g\" for %s | %s |" % (b, cutlen(p), p, ", ".join("%.2f\" -> %s" % (w, lab) for w, lab in rips)))
    L.append("| D | 15\" for P4 (x6) | one strip each, %.2f\" wide (the blank is %.2f\": 4 strips + margins) |" % (
        D1, PANELS["P4"][2]))
    L.append("| D | 19\" for P5 (x3), method A | one strip each, %.2f\", glued edge to edge |" % D1)
    L += ["", "## 3. Panels", "",
          "| Panel | Finished (blank) | Strips, in glue order | Width of strips | Needed (incl. joints and trim) | Glued width |",
          "|---|---|---|---|---|---|"]
    for p in PIDS:
        strips, have, need = widths[p]
        t, fl, fw, ft = PANELS[p]
        glued = have - JOINT * (len(strips) - 1) if p != "P4" else None
        L.append("| %s %s | %.0f x %.0f mm x %s (%.2f x %.2f\") | %s | %.2f\" | %.2f\" | %s |" % (
            p, t, fl * IN, fw * IN, ft, fl, fw, " + ".join("%s(%s)" % (lab.split(" ")[0], b) for b, _, lab in sorted(strips, key=lambda t: t[2])),
            have, need, "%.2f\"" % glued if glued else "not glued (each piece one blank)"))
    L += ["", "Every glued panel is at most %g\" wide, so it planes in one pass on a 15\" planer." % MAX_GLUED,
          "P1b is tight: rip P1b-4 from board C to exactly 4.13\" (14.44\" glued). The Shelf (P1c) has its own",
          "blank: on the back/top blank it made the panel 14.9\" wide, over the planer limit.",
          "Grain: P1a sides run up the side (along 301); P1b back vertical (along 294), top left to right; P1c shelf",
          "left to right; P2a drawer parts along their length; P2b slicing board along the slots (the board's 162",
          "side); slats along their length. On every blank the grain runs along X; on P2b X is the short side (186).", "",
          "## 4. Glue-up order", "",
          "1. Rough-plane all pieces of A, B and C to about 14 mm, sticker them overnight, then plane to 12.0 mm.",
          "2. Lay each panel out with the end-grain growth rings alternating up/down strip to strip, and the grain",
          "   running the same way (so the face planes and sands without tear-out).",
          "3. **Show face DOWN.** The CNC cuts the dados and grooves into the face that is UP on the spoilboard, which",
          "   is the inside face. Pick the best face of P1 and P2 and put it on the bottom (the outside of the sides,",
          "   back and drawer front).",
          "4. Glue each panel in one go with cauls, then plane it to 12.0 mm in one pass (all are under %g\")." % MAX_GLUED,
          "5. P3: glue P3-1 + P3-2 + P3-3 at 12 mm, then plane to 6.35 mm (1/4\"), taking equal amounts off both faces.",
          "6. Slats, method B (P4): plane board D to 7.0 mm full length, crosscut six 15\" pieces. Each piece is one",
          "   J7_SlatStrips blank (4 strips): 24 strips, 20 needed. Pick the 20 straightest.",
          "7. Slats, method A (P5): crosscut three 19\" pieces of D, plane them to about 8 mm, glue them edge to edge,",
          "   plane the panel to 7.0 mm, trim it to 362 x 264 mm, then glue the canvas over the whole back (see",
          "   cam\\README_CAM.txt). The mat is 10.4\" wide, so one 4.5\" strip of D is not enough: it must be glued up.",
          "8. Trim each panel square to its blank size on the table saw: " + ", ".join(
              "%s %.0f x %.0f" % (p, PANELS[p][1] * IN, PANELS[p][2] * IN) for p in PIDS) + " mm.",
          "9. Measure each panel's thickness before cutting: Z0 is the spoilboard, so thickness sets the dado depth",
          "   (aim for 12.0 +/- 0.2 mm; 7.0 for the slats, 8.0 with the canvas for the mat).", "",
          "## 5. Left over", ""]
    for b in "ABCD":
        L.append("- %s: %.0f\" x %g\"" % (b, leftover(b), BOARDS[b]))
    L += ["- D with method A instead: %.0f\" x %g\"." % (leftover("D", PLAN_D_MAT), BOARDS["D"]),
          "- B: one %.2f\" x %g\" strip (the spare half of the second P3 piece) and one %.2f\" x 13\" strip"
          " (what is left of the P1b half after P1c-3)." % (A2, cutlen("P3"), A2), "",
          "Thickness: 4/4 rough is plenty for 12 mm. Anything thinner than 5/8\" rough (about 16 mm) will not flatten",
          "to 12 mm.", ""]
    with open(os.path.join(HERE, "cutlist_ash_boards.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


COL = {"P1a": "#e9c98f", "P1b": "#f2b880", "P1c": "#f5d3a0", "P2a": "#c9dd9a", "P2b": "#a8d5b0", "P3": "#9cc7e0",
       "P4": "#e0a9c4", "P5": "#c9b3e6", "spare": "#eeeeee"}


def svg():
    s = 8.0      # px per inch
    x0, y0, gap = 40, 50, 40
    parts = []
    y = y0
    for b in "ABCD":
        W = BOARDS[b]
        parts.append('<text x="%d" y="%.0f" font-size="13" font-weight="bold">Board %s - %g" x 9\'</text>' % (x0, y - 8, b, W))
        parts.append('<rect x="%d" y="%.0f" width="%.0f" height="%.0f" fill="#fbf6ec" stroke="#6b4f23"/>' % (x0, y, BOARD_L * s, W * s))
        x = x0 + END_TRIM * s
        for p, rips in PLAN[b]:
            L = cutlen(p)
            yy = y + STRAIGHTEN * s
            for w, lab in rips:
                key = "spare" if lab == "spare" else (lab[:3] if lab[:3] in COL else p)
                parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#444"/>' % (
                    x, yy, L * s, w * s, COL[key]))
                parts.append('<text x="%.1f" y="%.1f" font-size="11">%s  %g" x %.2f"</text>' % (
                    x + 4, yy + w * s / 2 + 4, lab, L, w))
                yy += (w + KERF) * s
            x += (L + KERF) * s
        lo = leftover(b)
        parts.append('<text x="%.1f" y="%.1f" font-size="11" fill="#777">%s %.0f"</text>' % (
            x + 4, y + W * s / 2 + 4, "left over", lo))
        y += W * s + gap
    legend = " | ".join("%s %s" % (k, PANELS[k][0]) for k in PIDS)
    parts.append('<text x="%d" y="%.0f" font-size="11">Board D is shown for method B (six P4 slat pieces); method A uses three 19" pieces (P5) instead.</text>' % (x0, y))
    y += 16
    parts.append('<text x="%d" y="%.0f" font-size="11">Grain runs left to right. 1" end trim each end, 1/4" straight-line rip each edge, 1/8" kerf. Scale 8 px = 1 in.</text>' % (x0, y))
    parts.append('<text x="%d" y="%.0f" font-size="11">%s</text>' % (x0, y + 16, legend))
    width = x0 * 2 + BOARD_L * s
    with open(os.path.join(HERE, "boards_layout.svg"), "w", encoding="utf-8") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" font-family="sans-serif">\n'
                '<rect width="100%%" height="100%%" fill="white"/>\n%s\n</svg>\n' % (width, y + 30, "\n".join(parts)))


if __name__ == "__main__":
    w = check()
    md(w)
    svg()
    for p, (strips, have, need) in sorted(w.items()):
        print(p, "have %.2f need %.2f" % (have, need), [lab for _, _, lab in strips])
    for b in "ABCD":
        print(b, [(cutlen(p), p) for p, _ in PLAN[b]], "left %.1f" % leftover(b))
    print("D (method A)", [(cutlen(p), p) for p, _ in PLAN_D_MAT], "left %.1f" % leftover("D", PLAN_D_MAT))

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

# 2026-12-10 (lid-under-top, 455.6 x 335.2 x 326.4): the first four boards went into the `small` panels,
# so this is a new set: four 8" x 9' boards (A, B, C, E) for the 12 mm and 6.35 mm panels and one
# 5" x 10' board (D) for the slats.
BOARDS = {"A": 8.0, "B": 8.0, "C": 8.0, "E": 8.0, "D": 5.0}   # nominal width
BOARD_LEN = {"A": 108.0, "B": 108.0, "C": 108.0, "E": 108.0, "D": 120.0}
BOARD_ORDER = "ABCED"
BOARD_L = 108.0         # most boards; see BOARD_LEN
SLATS = 22


def blen(b):
    return BOARD_LEN[b]


MAX_GLUED = 14.5       # glued width limit: one pass through Max's 15" planer

# id: (title, finished L, finished W, finished T). Every glued panel is at most MAX_GLUED wide.
PANELS = {
    "P1a": ("Box sides blank (J12_BoxSides)", 726.2 / IN, 355.2 / IN, "12 mm"),
    "P1b": ("Box back and top blank (J12_BoxBackTop)", 948.6 / IN, 343.8 / IN, "12 mm"),
    "P1c": ("Shelf blank (J12_Shelf)", 467.6 / IN, 353.2 / IN, "12 mm"),
    "P2a": ("Drawer blank (J12_Drawer)", 810.2 / IN, 249.4 / IN, "12 mm"),
    "P2b": ("Slicing board blank (J12_SlicingBoard)", 426.6 / IN, 314.2 / IN, "12 mm"),
    "P3": ("Drawer bottom blank (J6_DrawerBottom)", 433.6 / IN, 321.2 / IN, "6.35 mm"),
    "P4": ("Slat strip blanks, method B (J7_SlatStrips; 6 pieces, not glued)", 463.6 / IN, 104 / IN, "7 mm"),
    "P5": ("Slat mat blank, method A (J7_SlatMat; canvas glued under it)", 463.6 / IN, 288 / IN, "7 mm"),
}
PIDS = ["P1a", "P1b", "P1c", "P2a", "P2b", "P3", "P4", "P5"]
SLAT_PIECE = 19.0       # P4: blank + 3/4"; board D is planed to 7 mm full length first, so no snipe allowance
SLAT_PIECES = 6


def usable(b):
    return BOARDS[b] - 2 * STRAIGHTEN


def halves(b):
    return (usable(b) - KERF) / 2


def cutlen(p):
    if p == "P4":
        return SLAT_PIECE
    return float(math.ceil(PANELS[p][1] + LEN_ADD))


def strip_w(p, n):
    """Equal strip width for panel p glued from n strips (joints and edge trim included)."""
    return round(math.ceil((PANELS[p][2] + EDGE_TRIM + JOINT * (n - 1)) / n * 100) / 100, 2)


A2 = halves("A")
D1 = usable("D")
N = {"P1a": 5, "P1b": 5, "P1c": 5, "P2a": 3, "P2b": 4, "P3": 4, "P5": 3}
W = {p: strip_w(p, n) for p, n in N.items()}


def two(p, i, q=None, j=None, note=""):
    """One 8" crosscut ripped into two strips: p-i and q-j (q may be another panel cut shorter later)."""
    second = (W[q], "%s-%d%s" % (q, j, note)) if q else (W[p], "%s-%d" % (p, i + 1))
    return [(W[p], "%s-%d" % (p, i)), second]


# Crosscut plan: board -> list of (panel, rips). Labels give the glue order (alternate the growth rings).
# The odd strip of P1a and P1c is cut from the spare half of a longer piece (P2a, P1b).
PLAN = {
    "A": [("P1b", two("P1b", 1)), ("P1b", two("P1b", 3)), ("P2b", two("P2b", 1))],
    "B": [("P1b", two("P1b", 5, "P1c", 5, " (cut %g in from it)" % cutlen("P1c"))), ("P2a", two("P2a", 1)),
          ("P1c", two("P1c", 1))],
    "C": [("P2a", two("P2a", 3, "P1a", 5, " (cut %g in from it)" % cutlen("P1a"))), ("P1a", two("P1a", 1)),
          ("P1a", two("P1a", 3))],
    "E": [("P1c", two("P1c", 3)), ("P3", two("P3", 1)), ("P3", two("P3", 3)), ("P2b", two("P2b", 3))],
    # method B: plane D to 7 mm full length, then six 19" pieces, each one J7_SlatStrips blank
    "D": [("P4", [(D1, "P4-%d" % (k + 1))]) for k in range(SLAT_PIECES)],
}
# method A instead: three pieces of D, ripped to width and glued edge to edge into the mat (P5-1..3)
PLAN_D_MAT = [("P5", [(W["P5"], "P5-%d" % (k + 1))]) for k in range(3)]


def need_width(p, n):
    return PANELS[p][2] + EDGE_TRIM + JOINT * (n - 1)


def check():
    rows = {}
    for b, cuts in list(PLAN.items()) + [("D", PLAN_D_MAT)]:
        used = 2 * END_TRIM + sum(cutlen(p) + KERF for p, _ in cuts)
        assert used <= blen(b), b
        for p, rips in cuts:
            assert sum(w for w, _ in rips) + KERF * (len(rips) - 1) <= usable(b) + 1e-6, (b, p, "rips too wide")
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
            assert n * 4 >= SLATS + 2, "not enough strips"
        else:
            need = need_width(p, n)
            assert have >= need, (p, have, need)
            assert have - JOINT * (n - 1) <= MAX_GLUED + 1e-6, (p, "too wide for the planer")
        out[p] = (strips, have, need)
    return out


def leftover(b, plan=None):
    used = 2 * END_TRIM + sum(cutlen(p) + KERF for p, _ in (plan or PLAN[b]))
    return blen(b) - used


def md(widths):
    L = ["# Breaking down the ash boards into panels", "",
         "For the lid-under-top box (455.6 x 335.2 x 326.4 mm, 2026-12-10). Boards: A, B, C and E 8\" x 9', D 5\" x 10',",
         "all 4/4 rough (about 1\"). A, B, C and E make the box and drawer panels, planed to 12 mm (the drawer",
         "bottom to 6.35 mm). Board D makes the slats, planed to 7 mm, by ONE of two CNC methods (P4 loose strips or",
         "P5 canvas mat). Panels are the CNC blanks in cam\\README_CAM.txt; grain runs along the panel length (the",
         "blank's long side, X). Generated by cutlist_ash_boards.py.", "",
         "Allowances: %g\" off each board end; a %g\" straight-line rip off each board edge (8\" -> %.2f\" usable,"
         " 5\" -> %.2f\"); crosscut length = finished length + at least 4\" (2\" spare at each end of the panel for planer"
         " snipe and end checks); %g\" lost per glue joint; %g\" edge trim per panel; %g\" kerf. The P4 slat pieces are cut"
         " %g\" from board D after it is planed to 7 mm."
         % (END_TRIM, STRAIGHTEN, usable("A"), usable("D"), JOINT, EDGE_TRIM, KERF, SLAT_PIECE), "",
         "## 1. Crosscut each board (in this order, from one end)", "",
         "| Board | Cuts | Left over |", "|---|---|---|"]
    for b in BOARD_ORDER:
        cuts = ", ".join("%g\" (%s)" % (cutlen(p), p) for p, _ in PLAN[b])
        L.append("| %s (%g\" x %g') | %s | %.0f\" x %g\" |" % (b, BOARDS[b], blen(b) / 12, cuts, leftover(b), BOARDS[b]))
    L.append("| D, method A instead | %s | %.0f\" x %g\" |" % (
        ", ".join("%g\" (%s)" % (cutlen(p), p) for p, _ in PLAN_D_MAT), leftover("D", PLAN_D_MAT), BOARDS["D"]))
    L += ["", "Board D, method B: plane the whole board to 7.0 mm FIRST, then crosscut the six %g\" pieces." % SLAT_PIECE, "",
          "## 2. Rip the crosscut pieces", "",
          "Straight-line rip one edge, joint it, then rip each 8\" piece into two strips of the width shown (each"
          " panel's strips are equal). Two strips are cut long and crosscut later: P1c-5 from the P1b piece on B, and"
          " P1a-5 from the P2a piece on C.", "",
          "| Board | Piece | Rip widths -> strip |", "|---|---|---|"]
    for b in BOARD_ORDER:
        if b == "D":
            continue
        for p, rips in PLAN[b]:
            L.append("| %s | %g\" for %s | %s |" % (b, cutlen(p), p, ", ".join("%.2f\" -> %s" % (w, lab) for w, lab in rips)))
    L.append("| D | %g\" for P4 (x6) | one strip each, %.2f\" wide (the blank is %.2f\": 4 strips + margins) |" % (
        SLAT_PIECE, D1, PANELS["P4"][2]))
    L.append("| D | %g\" for P5 (x3), method A | one strip each, %.2f\", glued edge to edge |" % (cutlen("P5"), W["P5"]))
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
    L += ["", "Every glued panel is at most %g\" wide, so it planes in one pass on a 15\" planer. P1a and P1c are"
          " within 0.05\" of that: rip their strips to the widths shown." % MAX_GLUED,
          "Grain: P1a sides run up the side (along 326); P1b back AND top left to right (the back is turned so P1b"
          " stays under 14.5\"); P1c shelf left to right; P2a drawer parts along their length; P2b slicing board left"
          " to right, across the slots (turned for the same reason); slats along their length. On every blank the"
          " grain runs along X.", "",
          "## 4. Glue-up order", "",
          "1. Rough-plane all pieces of A, B, C and E to about 14 mm, sticker them overnight, then plane to 12.0 mm.",
          "2. Lay each panel out with the end-grain growth rings alternating up/down strip to strip, and the grain",
          "   running the same way (so the face planes and sands without tear-out).",
          "3. **Show face DOWN.** The CNC cuts the dados and grooves into the face that is UP on the spoilboard, which",
          "   is the inside face. Pick the best face of P1 and P2 and put it on the bottom.",
          "4. Glue each panel in one go with cauls, then plane it to 12.0 mm in one pass (all are under %g\")." % MAX_GLUED,
          "5. P3: glue P3-1 to P3-4 at 12 mm, then plane to 6.35 mm (1/4\"), taking equal amounts off both faces.",
          "6. Slats, method B (P4): plane board D to 7.0 mm full length, crosscut six %g\" pieces. Each piece is one" % SLAT_PIECE,
          "   J7_SlatStrips blank (4 strips): 24 strips, %d needed. Pick the %d straightest." % (SLATS, SLATS),
          "7. Slats, method A (P5): crosscut three %g\" pieces of D, rip them to %.2f\", plane to about 8 mm, glue them" % (cutlen("P5"), W["P5"]),
          "   edge to edge, plane the panel to 7.0 mm, trim it to %.0f x %.0f mm, then glue the canvas over the whole back." % (
              PANELS["P5"][1] * IN, PANELS["P5"][2] * IN),
          "8. Trim each panel square to its blank size on the table saw: " + ", ".join(
              "%s %.0f x %.0f" % (p, PANELS[p][1] * IN, PANELS[p][2] * IN) for p in PIDS) + " mm.",
          "9. Measure each panel's thickness before cutting: Z0 is the spoilboard, so thickness sets the dado depth",
          "   (aim for 12.0 +/- 0.2 mm; 7.0 for the slats, 8.0 with the canvas for the mat).", "",
          "## 5. Left over", ""]
    for b in BOARD_ORDER:
        L.append("- %s: %.0f\" x %g\"" % (b, leftover(b), BOARDS[b]))
    L += ["- D with method A instead: %.0f\" x %g\"." % (leftover("D", PLAN_D_MAT), BOARDS["D"]),
          "- The unused part of the strips cut long: P1b-5's piece after P1c-5 (%g\"), P2a-3's piece after P1a-5 (%g\")."
          % (cutlen("P1b") - cutlen("P1c") - KERF, cutlen("P2a") - cutlen("P1a") - KERF), "",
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
    for b in BOARD_ORDER:
        Wd = BOARDS[b]
        parts.append('<text x="%d" y="%.0f" font-size="13" font-weight="bold">Board %s - %g" x %g\'</text>' % (x0, y - 8, b, Wd, blen(b) / 12))
        parts.append('<rect x="%d" y="%.0f" width="%.0f" height="%.0f" fill="#fbf6ec" stroke="#6b4f23"/>' % (x0, y, blen(b) * s, Wd * s))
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
            x + 4, y + Wd * s / 2 + 4, "left over", lo))
        y += Wd * s + gap
    legend = " | ".join("%s %s" % (k, PANELS[k][0]) for k in PIDS)
    parts.append('<text x="%d" y="%.0f" font-size="11">Board D is shown for method B (six P4 slat pieces); method A uses three 23" pieces (P5) instead.</text>' % (x0, y))
    y += 16
    parts.append('<text x="%d" y="%.0f" font-size="11">Grain runs left to right. 1" end trim each end, 1/4" straight-line rip each edge, 1/8" kerf. Scale 8 px = 1 in.</text>' % (x0, y))
    parts.append('<text x="%d" y="%.0f" font-size="11">%s</text>' % (x0, y + 16, legend))
    width = x0 * 2 + max(BOARD_LEN.values()) * s
    with open(os.path.join(HERE, "boards_layout.svg"), "w", encoding="utf-8") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" font-family="sans-serif">\n'
                '<rect width="100%%" height="100%%" fill="white"/>\n%s\n</svg>\n' % (width, y + 30, "\n".join(parts)))


if __name__ == "__main__":
    w = check()
    md(w)
    svg()
    for p, (strips, have, need) in sorted(w.items()):
        print(p, "have %.2f need %.2f" % (have, need), [lab for _, _, lab in strips])
    for b in BOARD_ORDER:
        print(b, [(cutlen(p), p) for p, _ in PLAN[b]], "left %.1f" % leftover(b))
    print("D (method A)", [(cutlen(p), p) for p, _ in PLAN_D_MAT], "left %.1f" % leftover("D", PLAN_D_MAT))

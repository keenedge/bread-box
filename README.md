# BreadBox

A parametric bread box in ash, modelled in FreeCAD 1.1 and cut on an Onefinity Elite Foreman
(48 x 48) with a Masso G3 controller.

The box is 394.5 W x 249.2 D x 332.5 H mm (branch `fit-glued-panels`, 2026-12-10). It is the
lid-under-top design (branch `lid-under-top`, 455.6 x 335.2 x 326.4) shrunk to the largest box that
fits the panels already glued and planed for the `small` design (354 x 207 x 301), using Max's
measured panel sizes and spacing (3/8 in between parts, at least 3/8 in to the long edges, 1 in to
the ends; on the back/top panel the cut may come to 1/4 in from the ends). The shelf panel sets the depth, the back/top panel the width, and the depth the height.
It has:

- a tambour door of 19 plain ash slats (379 x 12 x 7 mm) on a canvas backing, running in 8.4 mm
  grooves in the sides. The groove runs up the front, over the front bend (TopRadius 50,
  TopDropRadius 24: the lid bends at about R24) and straight back under the Top. The open lid lies
  flat under the Top, with its handle 36 mm short of the Top's front edge (`HandleProud`). The
  depth is derived (`PathEndY`) so the straight run holds the open lid;
- a shelf;
- a Back flush at the rear, lapped by the Top; its ends are rabbeted to a 6.6 mm lip that sits 6 mm
  into a rabbet along each side's back edge (the same joint as the Top's lip);
- a drawer with a slicing board.

`BreadBox_param_v2_section_closed.png` / `_open.png` show the side section (written by
`design_changes/render_section.py`). The CAM, NC files, cut list and panel layout were rebuilt for
this box on 2026-12-10; each CAM job's stock is the measured panel (`PANELS_IN` in
`cam/build_cam_12mm.py`) with the parts centred on it. The older renders (`BreadBox_param_v2_*.png`
other than the sections) and the STEP export are still from the `small` design.

## Current spec

- Stock: 12 mm (0.472 in) ash. The drawer bottom is 6.35 mm (1/4 in); the slats are 7 mm, from
  board D. The panels are glued up from 4/4 boards, each panel at most 14.5 in wide so it fits a
  15 in planer.
- Tool: one 1/4 in (6.35 mm) 2-flute flat endmill (T2) for every operation, except the V-grooves of
  the slat mat (method A), which use T3, a 30 deg V-bit.
- Slats, made on the CNC one of two ways (pick one):
  - Method B, J7_SlatStrips: loose 12 mm strips, 4 per 16.5 in piece of board D planed to 7 mm. Run
    it on 5 pieces (20 strips, 19 needed), then glue the strips to the canvas.
  - Method A, J7_SlatMat: glue up a 7 mm mat from 3 strips of board D, glue the canvas over its
    back, lay it canvas down; T3 cuts a V at every slat joint down to 0.2 mm above the canvas, T2
    trims the edges. No tabs: tape or clamp it outside the trim.
- Speeds and feeds: 18000 rpm spindle, 145 in/min feed, 35 in/min plunge and ramp.
  - Roughing enters on a 5 deg ramp and leaves 0.3 mm on the walls.
  - A full-depth climb finish pass follows each roughing pass.
  - Each part is held by 8 tabs, 12 x 6 mm (3 mm high on the drawer bottom). Facing tabs of
    neighbouring parts are staggered. Slat strips: 4 tabs each, 3 mm high, lined up so facing
    tabs join.
- Nesting: neighbouring parts are 1 in + 2 tab widths (49.4 mm) apart, which leaves at least
  1 in of solid wood between cuts.
- Post: Masso G3, inches (G20), one .nc file per operation.
- Zero: Z0 is the top of the spoilboard, not the top of the stock. X0 Y0 is the front-left corner
  of the blank. The machined face is the inside face, so the show face goes down.

See `cam/README_CAM.txt` before cutting. It covers the blanks, layout, run order, tabs, and the
work done by hand.

## Folder map

| Path | What it is |
|---|---|
| `BreadBox_param_v2.FCStd` | The current parametric model. Edit its `Dims` spreadsheet to change sizes. |
| `BreadBox_param_v2.step`, `BreadBox_param_v2_*.png` | STEP export and renders of the current model (closed, open, rear and joint details) |
| `validate_model.py` | Checks the model for overlaps, joint clashes and the tambour track |
| `cam/param_v2/BreadBox_CAM_12mm.FCStd` | The CAM file with all 8 jobs: BoxSides, BoxBackTop, Shelf, Drawer, SlicingBoard, DrawerBottom, SlatStrips, SlatMat |
| `cam/param_v2/per_op/` | The posted G-code, one file per operation, and `check_report.txt` |
| `cam/build_cam_12mm.py` | Builds the CAM jobs from the model (nesting, pockets, ramps, finish passes, tabs) |
| `cam/post_per_op.py` | Posts every job to per-operation .nc files |
| `cam/check_nc.py` | Checks the .nc files: units, tool, depths, gouges, blank limits, tabs, and the solid wood and tab spacing between parts; for the V-grooves, depth above the canvas and groove positions |
| `cam/sim_nc.py`, `cam/sim_export_parts.py`, `cam/param_v2/sim/` | Simulation of the posted G-code (Z-map, 0.2 mm): per job the remaining stock as STL, top and isometric PNGs, and `sim_report.md` (gouges, uncut material, tabs as cut, V-groove depth). Export the reference with freecadcmd, then `python cam/sim_nc.py`. |
| `cam/tab_spacing.py` | Staggers the tabs that face another part, so that no two parts' tabs are within 38 mm |
| `cam/cam_ops_dump.py`, `cam/cam_ops.json` | Operation settings dumped from the CAM file (in FreeCAD) for the pass table |
| `cam/cam_passes.py`, `cam/cam_passes.md` | Table of passes, feeds and run times |
| `cam/readme_cam_write.py`, `cam/readme_cam_runorder.py`, `cam/README_CAM.tmpl` | Rewrite `README_CAM.txt` (run order, run times, check result) from the template and the check report |
| `cam/README_CAM.txt` | Shop sheet for running the jobs |
| `cutlist_ash.py`, `cutlist_ash.md/.csv` | Cut list and glued panels |
| `cutlist_ash_boards.py`, `cutlist_ash_boards.md`, `boards_layout.svg` | Board breakdown for the 455.6 lid-under-top box (new lumber). NOT used on this branch: the panels are already glued; only its slat (P4/P5) sizes apply. |
| `panels_layout.py`, `panels_layout.svg/.json` | The shop drawing. It shows the board breakdown first, then each panel with its strips and the parts nested on it, tabs included. |
| `panels_layout.pdf` | The same drawing for printing: one US Letter landscape page per section (panel list and legend, P1a to P3 on the measured panels, P4 slat strips, P5 slat mat), 9 pages. Each page is at a fixed scale (1:2 to 1:6) with a scale bar, dimensions and a title block listing that job's .nc files. Print it at 100%. |
| `backups/` (not in git) | Dated local copies from before the repo existed |

## Rebuild after a model change

Run these in FreeCAD's Python console, with `BreadBox_param_v2.FCStd` open, in this order:

```python
import sys; sys.path.insert(0, r"D:\projects\breadbox\cam")
import build_cam_12mm as C; C.build_all()                         # 1. CAM jobs (saves the CAM file)
exec(open(r"D:\projects\breadbox\cam\post_per_op.py").read())     # 2. post the .nc files
exec(open(r"D:\projects\breadbox\cam\check_nc.py").read())        # 3. check them
```

Then rebuild the cut list and the drawings:

```python
import cam_ops_dump; cam_ops_dump.run()                           # 4. operation settings -> cam_ops.json
```

```
python cutlist_ash.py                                             # 5. cut list (plain Python)
python cutlist_ash_boards.py                                      # 6. board breakdown
python cam\cam_passes.py                                          # 7. pass table
```

```python
exec(open(r"D:\projects\breadbox\panels_layout.py").read())       # 8. panel layout SVG + PDF (in FreeCAD)
```

`check_nc.py` takes several minutes; it can also run outside the GUI:
`freecadcmd -c "exec(open(r'D:\projects\breadbox\cam\check_nc.py').read())"`.

## Build steps

1. Boards: follow `cutlist_ash_boards.md`. Plane A-C to 12 mm and glue up the panels; plane
   board D to 7 mm for the slats.
2. CNC: run the jobs in `cam/README_CAM.txt` (J12 and J6 jobs, then ONE of the two slat jobs).
3. Cut the parts free of their tabs and sand the tab stubs flush. Hand work: the slicing board's
   underside corner ease, the crumb tray, the pull and the handle.
4. Slats:
   - Method B: lay the 19 best strips face down on a flat board, tight edge to edge and square, with
     their ends lined up; glue the canvas (349 x 228 mm) on with its ends 15 mm in from each slat
     end, so only wood runs in the grooves. Flex the door once the glue is dry.
   - Method A: after the job, cut the canvas back 15 mm from each slat end and flex the mat
     joint by joint: the 0.2 mm of wood left over the canvas at each V breaks cleanly.
5. Dry-fit the box. The grooves are closed, so the tambour door goes in at glue-up: glue the
   Shelf, Back and Top to one side, slide the door into that side's groove, then add the other
   side. Fit the drawer and the slicing board last.

If the CAM rebuild stops with "label ... is taken", save, close and reopen the CAM document, then
run it again. Do not open the CAM operations' task panels while a script runs: an operation created
in a job with two tool controllers asks which to use, and that dialog stalls a script.

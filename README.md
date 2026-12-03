# BreadBox

A parametric bread box in ash, modelled in FreeCAD 1.1 and cut on an Onefinity Elite Foreman
(48 x 48) with a Masso G3 controller.

The box is 354 W x 200 D x 294 H mm (a 330 x 180 x 180 chamber). It has:

- a tambour door running in grooves in the sides;
- a shelf;
- a Top that laps the Back;
- a drawer with a slicing board.

## Current spec

- Stock: 12 mm (0.472 in) ash. The drawer bottom is 6.35 mm (1/4 in). The panels are glued up from
  4/4 boards, each panel at most 14.5 in wide so it fits a 15 in planer.
- Tool: one 1/4 in (6.35 mm) 2-flute flat endmill (T2) for every operation.
- Speeds and feeds: 18000 rpm spindle, 145 in/min feed, 35 in/min plunge and ramp.
  - Roughing enters on a 5 deg ramp and leaves 0.3 mm on the walls.
  - A full-depth climb finish pass follows each roughing pass.
  - Each part is held by 8 tabs, 12 x 6 mm. Facing tabs of neighbouring parts are staggered.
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
| `cam/param_v2/BreadBox_CAM_12mm.FCStd` | The CAM file with all 5 jobs: BoxSides, BoxBackTop, Drawer, SlicingBoard, DrawerBottom |
| `cam/param_v2/per_op/` | The posted G-code, one file per operation, and `check_report.txt` |
| `cam/build_cam_12mm.py` | Builds the CAM jobs from the model (nesting, pockets, ramps, finish passes, tabs) |
| `cam/post_per_op.py` | Posts every job to per-operation .nc files |
| `cam/check_nc.py` | Checks the .nc files: units, tool, depths, gouges, blank limits, tabs, and the solid wood and tab spacing between parts |
| `cam/tab_spacing.py` | Staggers the tabs that face another part, so that no two parts' tabs are within 38 mm |
| `cam/cam_passes.py`, `cam/cam_passes.md` | Table of passes, feeds and run times |
| `cam/README_CAM.txt` | Shop sheet for running the jobs |
| `cutlist_ash.py`, `cutlist_ash.md/.csv` | Cut list and glued panels |
| `cutlist_ash_boards.py`, `cutlist_ash_boards.md`, `boards_layout.svg` | How the four 9 ft boards break down into strips. Each crosscut is 4 in longer than its panel (2 in spare each end). The same drawing is section 1 of `panels_layout.svg`. |
| `panels_layout.py`, `panels_layout.svg/.json` | The shop drawing. It shows the board breakdown first, then each panel with its strips and the parts nested on it, tabs included. |
| `panels_layout.pdf` | The same drawing for printing: one US Letter landscape page per section (boards, P1a to P3, P4). Each page is at a fixed scale (1:3 to 1:12) with a scale bar, dimensions and a title block listing that job's .nc files. Print it at 100%. |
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

```
python cutlist_ash.py                                             # 4. cut list (plain Python)
```

```python
exec(open(r"D:\projects\breadbox\panels_layout.py").read())       # 5. panel layout SVG + PDF (in FreeCAD)
```

If the CAM rebuild stops with "label ... is taken", save, close and reopen the CAM document, then
run it again.

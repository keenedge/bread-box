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
  - Each part is held by 8 tabs, 12 x 6 mm.
- Post: Masso G3, inches (G20), one .nc file per operation.
- Zero: Z0 is the top of the spoilboard, not the top of the stock. X0 Y0 is the front-left corner
  of the blank. The machined face is the inside face, so the show face goes down.

See `cam/README_CAM.txt` before cutting. It covers the blanks, layout, run order, tabs, and the
work done by hand.

## Folder map

| Path | What it is |
|---|---|
| `BreadBox_param_v2.FCStd` | The current parametric model. Edit its `Dims` spreadsheet to change sizes. |
| `BreadBox_param_v2.step`, `*_v2_*.png` | STEP export and renders of the current model |
| `validate_model.py` | Checks the model for overlaps, joint clashes and the tambour track |
| `cam/param_v2/BreadBox_CAM_12mm.FCStd` | The CAM file with all 5 jobs: BoxSides, BoxBackTop, Drawer, SlicingBoard, DrawerBottom |
| `cam/param_v2/per_op/` | The posted G-code, one file per operation, and `check_report.txt` |
| `cam/build_cam_12mm.py` | Builds the CAM jobs from the model (nesting, pockets, ramps, finish passes, tabs) |
| `cam/post_per_op.py` | Posts every job to per-operation .nc files |
| `cam/check_nc.py` | Checks the .nc files: units, tool, depths, gouges, blank limits and tabs |
| `cam/cam_passes.py`, `cam/cam_passes.md` | Table of passes, feeds and run times |
| `cam/README_CAM.txt` | Shop sheet for running the jobs |
| `cutlist_ash.py`, `cutlist_ash.md/.csv`, `cutlist_ash_panels.svg` | Cut list and glued panels |
| `cutlist_ash_boards.py`, `cutlist_ash_boards.md`, `boards_layout.svg` | How the four 9 ft boards break down into strips |
| `panels_layout.py`, `panels_layout.svg/.json` | Each panel with its strips and the parts nested on it |
| `BreadBox.*`, `BreadBox_mcp.*`, `BreadBox_param.*`, `BreadBox_CAM.FCStd`, `BreadBox_param_v2_pre_*.FCStd`, `BreadBox_param_v2_joinery.*`, `breadbox*.py`, `cam/build_cam*.py` (other than `_12mm`), `cam/nc_to_inches.py` | Earlier versions, kept for reference. They are out of date. |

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
exec(open(r"D:\projects\breadbox\panels_layout.py").read())       # 5. panel layout (in FreeCAD)
```

If the CAM rebuild stops with "label ... is taken", save, close and reopen the CAM document, then
run it again.

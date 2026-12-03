BREAD BOX CAM - 12 mm ash, ONE TOOL - Onefinity Elite Foreman (48x48), Masso G3       (2026-12-03, resized: 330 W x 180 H x 180 D chamber, box 354 x 200 x 294; Top laps the Back)

CURRENT FILES: cam\param_v2\per_op\   one .nc file per operation, inches (G20), 58 files.
PANELS: every glued blank is at most 14.5 in wide so it planes in one pass on a 15 in planer
  (split 2026-12-03; the 971 x 436 Box and 517 x 412 Drawer blanks are in
  backups\20261203_191300_pre_split_p1, old files in per_op_superseded).
TOP / BACK JOINT: the Top runs the full depth (100 deep) and laps the Back: its underside is
  rabbeted 5.4 mm on the ends and back, leaving a 6.6 mm lip that sits in rabbets along the top
  of the sides and over the Back's top edge. The Back stops 6.6 mm under the top (287.4 high).
CAM FILE:      cam\param_v2\BreadBox_CAM_12mm.FCStd   (J12_BoxSides, J12_BoxBackTop, J12_Drawer, J12_SlicingBoard, J6_DrawerBottom)
Older 12.7 mm and 3-tool files were moved to backups\20261203_090234_pre_12mm_quarter\old_nc so
none can be picked by mistake. The old BreadBox_CAM.FCStd (12/15/18/6 mm build) was removed
from the repo on 2026-12-03 (it is in git history, commit 541593e).
The old cam\param_v2\BreadBox_CAM_drawer.FCStd was retired to backups\20261203_101532_pre_cam_merge.
The 420 x 270 x 360 version (before the resize) is in backups\20261203_104001_pre_resize_330.
The Carcass/Top-dado version is in backups\20261203_184000_pre_box_top (old J12_Carcass files in
per_op_superseded). Carcass is now called Box everywhere.

TOOL (the only one): T2, 1/4 in (6.35 mm) 2-flute flat endmill, 18000 rpm on the spindle
  feed 3683 mm/min (145 in/min, 0.004 in chip load), plunge and ramp 889 mm/min (35 in/min).
  Each file calls "T2 M6" and "M3 S18000". Load the 1/4 in bit once; every file uses it.
  Feeds are starting values, not tested cuts. Air-cut the first file of each job.

ZERO - READ THIS
  Z0 = TOP OF THE SPOILBOARD, not the top of the stock. Touch off the bit on the spoilboard
  (or on a plate on the spoilboard, subtracting the plate). Depths are measured up from the
  spoilboard: a blank thinner than stated cuts shallower dadoes, a thicker one cuts deeper.
  Measure the blank first: 12.0 mm (0.472 in) for J12 jobs, 6.35 mm (0.250 in) for J6.
  Through cuts go to Z -0.2 mm (-0.0079 in) into the spoilboard.
  X0 Y0 = FRONT-LEFT corner of the blank. G54. Blank long side along X, grain along X.
  Safe Z: 17 mm (0.6693 in) for J12 jobs, 11.35 mm (0.4469 in) for J6: blank top + 5 mm.
  Clamp outside the blank or screw in the corners: parts sit 12 mm from the blank edges.

BLANKS (finished, flat, glued panels - see cutlist_ash_boards.md for the strips)
  J12_BoxSides      661 x 224 x 12 mm   (26.04 x  8.82 x 0.472 in)   P1a, exact X 661.4
  J12_BoxBackTop    703 x 352 x 12 mm   (27.67 x 13.86 x 0.472 in)   P1b, exact 702.8 x 352.1
  J12_Drawer        573 x 249 x 12 mm   (22.57 x  9.82 x 0.472 in)   P2a, exact 573.4 x 249.4
  J12_SlicingBoard  179 x 325 x 12 mm   ( 7.05 x 12.80 x 0.472 in)   P2b, grain along X = the SHORT side
  J6_DrawerBottom   332 x 186 x 6.35 mm (13.07 x  7.32 x 0.250 in)   P3
  All five jobs are in ONE CAM file: cam\param_v2\BreadBox_CAM_12mm.FCStd. The model
  (BreadBox_param_v2.FCStd) is design only. The jobs hold shape copies of the parts, not live
  links: rebuild after changing Dims (see below).
  Gaps: 12 mm to the blank edge (10 mm on the BackTop's front and back edges). Between two parts
  the gap is 49.4 mm = 1 in + 2 tab widths, which leaves at least 1 in of solid wood between the
  two cutter paths (36.7 mm). Exception: Top above Shelf has a 38.1 mm gap = 1 in of solid wood.
  Board crosscuts are 4 in longer than these blanks (2 in spare each end), see cutlist_ash_boards.md.

LAYOUT (lower-left corner of each part, mm from X0 Y0; grain along X)
  J12_BoxSides     SideLeft (12, 12)  SideRight (355.4, 12)        sides end to end, grain up the side
  J12_BoxBackTop   Back (12, 12)  Shelf (348.8, 10)  Top (348.8, 242.1)
  J12_Drawer       DrawerFront (12, 12)  DrawerBack (12, 149.4)  DrawerSideL (387.4, 12)  DrawerSideR (387.4, 149.4)
  J12_SlicingBoard SlicingBoard (12, 12)                        grain along the slots (board's 155 side)
  J6_DrawerBottom  DrawerBottom (12, 12)
  Machined face up on every part; no flips. The machined face is the INSIDE face (the Top's
  underside), so put the best show face DOWN on the spoilboard.

RUN ORDER - run the files of a job in their NN order (each roughing file, then its _Finish file;
  pockets first, outside profiles last). Z = deepest Z from the spoilboard; min = estimate.
  Finish files run one full-depth climb pass on the walls (0.3 mm, 0.012 in).
J12_BoxSides (about 10 min)
  01_T2_Pocket_SideLeft_TambourGroove                        Z   7.0 mm ( 0.2756 in)  0.7 min
  02_T2_Pocket_SideLeft_TambourGroove_Finish                 Z   7.0 mm ( 0.2756 in)  0.3 min
  03_T2_Pocket_SideLeft_TopRabbet                            Z   6.0 mm ( 0.2362 in)  0.8 min
  04_T2_Pocket_SideLeft_TopRabbet_Finish                     Z   6.0 mm ( 0.2362 in)  0.1 min
  05_T2_Pocket_SideLeft_ShelfDado                            Z   6.0 mm ( 0.2362 in)  0.9 min
  06_T2_Pocket_SideLeft_ShelfDado_Finish                     Z   6.0 mm ( 0.2362 in)  0.2 min
  07_T2_Pocket_SideRight_TambourGroove                       Z   7.0 mm ( 0.2756 in)  0.7 min
  08_T2_Pocket_SideRight_TambourGroove_Finish                Z   7.0 mm ( 0.2756 in)  0.4 min
  09_T2_Pocket_SideRight_ShelfDado                           Z   6.0 mm ( 0.2362 in)  0.9 min
  10_T2_Pocket_SideRight_ShelfDado_Finish                    Z   6.0 mm ( 0.2362 in)  0.2 min
  11_T2_Pocket_SideRight_TopRabbet                           Z   6.0 mm ( 0.2362 in)  0.8 min
  12_T2_Pocket_SideRight_TopRabbet_Finish                    Z   6.0 mm ( 0.2362 in)  0.2 min
  13_T2_Profile_SideLeft_outline                             Z  -0.2 mm (-0.0079 in)  1.3 min   8 tabs
  14_T2_Profile_SideLeft_outline_Finish                      Z  -0.2 mm (-0.0079 in)  0.4 min
  15_T2_Profile_SideRight_outline                            Z  -0.2 mm (-0.0079 in)  1.3 min   8 tabs
  16_T2_Profile_SideRight_outline_Finish                     Z  -0.2 mm (-0.0079 in)  0.5 min
J12_BoxBackTop (about 12 min)
  01_T2_Pocket_Back_ShelfDado                                Z   6.0 mm ( 0.2362 in)  1.2 min
  02_T2_Pocket_Back_ShelfDado_Finish                         Z   6.0 mm ( 0.2362 in)  0.3 min
  03_T2_Pocket_Top_LipRabbet                                 Z   6.6 mm ( 0.2598 in)  2.2 min
  04_T2_Pocket_Top_LipRabbet_Finish                          Z   6.6 mm ( 0.2598 in)  0.5 min
  05_T2_Pocket_Top_LipEase                                   Z   2.9 mm ( 0.1152 in)  2.1 min
  06_T2_Pocket_Top_LipEase_Finish                            Z   2.9 mm ( 0.1152 in)  0.2 min
  07_T2_Profile_Back_outline                                 Z  -0.2 mm (-0.0079 in)  1.5 min   8 tabs
  08_T2_Profile_Back_outline_Finish                          Z  -0.2 mm (-0.0079 in)  0.5 min
  09_T2_Profile_Shelf_outline                                Z  -0.2 mm (-0.0079 in)  1.5 min   8 tabs
  10_T2_Profile_Shelf_outline_Finish                         Z  -0.2 mm (-0.0079 in)  0.5 min
  11_T2_Profile_Top_outline                                  Z  -0.2 mm (-0.0079 in)  1.3 min   8 tabs
  12_T2_Profile_Top_outline_Finish                           Z  -0.2 mm (-0.0079 in)  0.5 min
J12_Drawer (about 17 min)
  01_T2_Pocket_DrawerFront_BoardRabbet                       Z   9.0 mm ( 0.3543 in)  0.9 min
  02_T2_Pocket_DrawerFront_BoardRabbet_Finish                Z   9.0 mm ( 0.3543 in)  0.2 min
  03_T2_Pocket_DrawerFront_SideDadosAndBottomGroove          Z   6.0 mm ( 0.2362 in)  2.6 min
  04_T2_Pocket_DrawerFront_SideDadosAndBottomGroove_Finish   Z   6.0 mm ( 0.2362 in)  0.4 min
  05_T2_Pocket_DrawerBack_BoardRabbet                        Z   9.0 mm ( 0.3543 in)  0.9 min
  06_T2_Pocket_DrawerBack_BoardRabbet_Finish                 Z   9.0 mm ( 0.3543 in)  0.3 min
  07_T2_Pocket_DrawerBack_BottomGroove                       Z   6.0 mm ( 0.2362 in)  0.7 min
  08_T2_Pocket_DrawerBack_BottomGroove_Finish                Z   6.0 mm ( 0.2362 in)  0.3 min
  09_T2_Pocket_DrawerSideL_BoardRabbet                       Z   9.0 mm ( 0.3543 in)  0.7 min
  10_T2_Pocket_DrawerSideL_BoardRabbet_Finish                Z   9.0 mm ( 0.3543 in)  0.2 min
  11_T2_Pocket_DrawerSideL_BottomGrooveAndBackDado           Z   6.0 mm ( 0.2362 in)  1.4 min
  12_T2_Pocket_DrawerSideL_BottomGrooveAndBackDado_Finish    Z   6.0 mm ( 0.2362 in)  0.3 min
  13_T2_Pocket_DrawerSideR_BoardRabbet                       Z   9.0 mm ( 0.3543 in)  0.6 min
  14_T2_Pocket_DrawerSideR_BoardRabbet_Finish                Z   9.0 mm ( 0.3543 in)  0.2 min
  15_T2_Pocket_DrawerSideR_BottomGrooveAndBackDado           Z   6.0 mm ( 0.2362 in)  1.4 min
  16_T2_Pocket_DrawerSideR_BottomGrooveAndBackDado_Finish    Z   6.0 mm ( 0.2362 in)  0.3 min
  17_T2_Profile_DrawerFront_outline                          Z  -0.2 mm (-0.0079 in)  1.2 min   8 tabs
  18_T2_Profile_DrawerFront_outline_Finish                   Z  -0.2 mm (-0.0079 in)  0.4 min
  19_T2_Profile_DrawerBack_outline                           Z  -0.2 mm (-0.0079 in)  1.2 min   8 tabs
  20_T2_Profile_DrawerBack_outline_Finish                    Z  -0.2 mm (-0.0079 in)  0.4 min
  21_T2_Profile_DrawerSideL_outline                          Z  -0.2 mm (-0.0079 in)  1.0 min   8 tabs
  22_T2_Profile_DrawerSideL_outline_Finish                   Z  -0.2 mm (-0.0079 in)  0.3 min
  23_T2_Profile_DrawerSideR_outline                          Z  -0.2 mm (-0.0079 in)  1.0 min   8 tabs
  24_T2_Profile_DrawerSideR_outline_Finish                   Z  -0.2 mm (-0.0079 in)  0.3 min
J12_SlicingBoard (about 11 min)
  01_T2_Pocket_SlicingBoard_Slots                            Z  -0.2 mm (-0.0079 in)  8.1 min
  02_T2_Pocket_SlicingBoard_Slots_Finish                     Z  -0.2 mm (-0.0079 in)  1.3 min
  03_T2_Profile_SlicingBoard_outline                         Z  -0.2 mm (-0.0079 in)  1.2 min   8 tabs
  04_T2_Profile_SlicingBoard_outline_Finish                  Z  -0.2 mm (-0.0079 in)  0.4 min
J6_DrawerBottom (about 1 min)
  01_T2_Profile_DrawerBottom_outline                         Z  -0.2 mm (-0.0079 in)  0.8 min   8 tabs
  02_T2_Profile_DrawerBottom_outline_Finish                  Z  -0.2 mm (-0.0079 in)  0.4 min

PASSES (full table: cam\cam_passes.md, from cam\cam_passes.py)
  Roughing: 5 deg ramp entry (along the cut), leaves 0.3 mm (0.012 in) on the walls.
    Pockets: offset clearing, 40% stepover (0.100 in), climb, 3.175 mm (0.125 in) per pass.
    Slots and grooves 7.2 mm wide or less: 2.54 mm (0.100 in) per pass; the 6.6 mm grooves and
    slots can only leave 0.10 mm, the LipEase relief 0.20 mm.
    Profiles: outside, CW (climb), equal passes: 3 x 4.07 mm on 12.2 mm, 2 x 3.28 mm on 6.55 mm.
  Finish: one full-depth wall pass per pocket and profile, climb, plunging in the cleared cut.
  Pass counts: 3 mm pockets 1 + finish; 6 mm pockets 2 + finish; 6.6 mm grooves 3 + finish;
  LipEase 4 + finish; slots 5 + finish; 12 mm profiles 3 + finish; J6 profile 2 + finish.
  Adaptive clearing is not used.

TABS: 8 per part, 12 mm wide (0.47 in). 6 mm high on the 12 mm parts (tab top Z 5.8 mm, 0.228 in);
  3 mm high on the 6.35 mm drawer bottom (tab top Z 2.8 mm). The finish pass lifts over the same
  tabs. They start evenly spaced round each outline, clear of the corners; where two parts face
  each other, the tabs are slid along the straight runs so no tab is within 38 mm (1.5 in) of a
  tab of the other part (cam	ab_spacing.py). Outer-edge tabs are not moved. Cut free, sand flush.

CHECKED (cam\check_nc.py -> per_op\check_report.txt): every file has G20 and no G21/G43/G49, only
T2, M3 S18000, M30 at the end; every cutter position is inside the blank; the deepest Z matches
the operation; no cutting move touches a finished part (sampled every 1.5 mm); no rapid across
the blank below its top; every profile reaches its tab top. Per job it also reports the solid
wood left between neighbouring parts (at least 25.4 mm, 1 in) and the distance between the nearest
tabs of two parts (at least 38 mm).

DONE BY HAND (a flat 1/4 in bit from above cannot make these)
  - Slicing board: 2.5 mm x 45 deg ease on the underside of its 4 round corners (BoardCornerEase).
    It clears the round ends of the stopped rabbets in the drawer sides and back. File or sand it.
  - Slats (18 of 338 x 12 x 8) and the 36 tongues (20 x 8 x 6): table saw, see cutlist_ash.md.
  - Crumb tray (sheet metal); pull and handle (round bar) and their post holes.

INSIDE CORNERS are R3.175 (the bit radius). The model already allows for them:
  - The Shelf tongues stop 6.5 mm short of the front ends of their stopped dadoes (JointEase).
  - The Top's lip is relieved underneath for 6.5 mm at its front ends (LipEase) to clear the round
    bottom corner at the front end of each side rabbet; the top surface stays flush and whole.
  - Side dadoes run 3.5 mm past the back panel joint (DadoRunout), hidden behind the back.
  - Slicing board corners R5 plus the underside ease above.
  No chisel work is needed at the stopped ends.

REBUILD AFTER A MODEL CHANGE
  In FreeCAD, with BreadBox_param_v2 open (the script opens or creates BreadBox_CAM_12mm):
    import sys; sys.path.insert(0, r"D:\projects\breadbox\cam")
    import build_cam_12mm as C; C.build_all()
    exec(open(r"D:\projects\breadbox\cam\post_per_op.py").read())
    exec(open(r"D:\projects\breadbox\cam\check_nc.py").read())
  If the rebuild stops with "label ... is taken", save, close and reopen the document, then rerun.
  Posting from the CAM menu works too, with each job's own settings (OrderOutputBy Operation,
  SplitOutput, output D:\projects\breadbox\cam\param_v2\per_op\%j.nc); FreeCAD then adds -1, -2 ...
  to the file names, which post_per_op.py leaves off.

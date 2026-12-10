BREAD BOX CAM - 12 mm ash, Onefinity Elite Foreman (48x48), Masso G3       (2026-12-10, branch lid-under-top: box 455.6 W x 335.2 D x 326.4 H; 8.4 mm tambour groove; 22 plain 7 x 12 slats on canvas, stored flat under the Top when open)

CURRENT FILES: cam\param_v2\per_op\   one .nc file per operation, inches (G20), 69 files.
CAM FILE:      cam\param_v2\BreadBox_CAM_12mm.FCStd   (8 jobs: J12_BoxSides, J12_BoxBackTop, J12_Shelf,
               J12_Drawer, J12_SlicingBoard, J6_DrawerBottom, J7_SlatStrips, J7_SlatMat)
SLATS: two CNC methods; make the slats ONE way:
  J7_SlatStrips (method B) - loose strips from board D planed to 7 mm, 4 per blank, run on 6 blanks.
  J7_SlatMat    (method A) - a glued-up 7 mm mat with canvas glued under it, V-grooved into slats.
PANELS: every glued blank is at most 14.5 in wide so it planes in one pass on a 15 in planer. The
  Shelf has its own blank (J12_Shelf). To stay under 14.5 in, the Back's grain runs left to right
  and the slicing board's grain runs left to right (across the slots); the sides' blank has 10 mm
  edge margins.
TOP / BACK JOINT: the Top runs the full depth (235 deep) and laps the Back: its underside is
  rabbeted 5.4 mm on the ends and back, leaving a 6.6 mm lip that sits in rabbets along the top
  of the sides and over the Back's top edge. The Back stops 6.6 mm under the top (319.8 high).
TAMBOUR GROOVE: 8.4 mm wide x 5 mm deep, cleared as a pocket (2.5 mm passes) plus a finish pass.
  The groove runs up the front, over the R89 top bend and straight back under the Top, ending
  just in front of the Back; the open lid lies flat in that run. The 7 mm slats ride 0.44 mm in
  from the groove centre. The grooves are closed, so the door goes in at glue-up.
Older versions: git tag `small` (354 x 207 x 301, the box the first panels were glued for),
  branch lid-drawer-link (abandoned), backups\ and git history.

TOOLS
  T2, 1/4 in (6.35 mm) 2-flute flat endmill, 18000 rpm: every file except one.
    feed 3683 mm/min (145 in/min, 0.004 in chip load), plunge and ramp 889 mm/min (35 in/min).
  T3, 30 deg V-bit, 1/4 in shank, 18000 rpm: ONLY J7_SlatMat-01 (the V-grooves).
    feed 1524 mm/min (60 in/min), plunge 508 mm/min (20 in/min). Conservative starting values.
  Each file calls its tool ("T2 M6" or "T3 M6") and "M3 S18000". There is no tool-length
  offset in the files (no G43): RE-ZERO Z after every tool change (on the spoilboard, see below).
  Feeds are starting values, not tested cuts. Air-cut the first file of each job.

ZERO - READ THIS
  Z0 = TOP OF THE SPOILBOARD, not the top of the stock. Touch off the bit on the spoilboard
  (or on a plate on the spoilboard, subtracting the plate). Depths are measured up from the
  spoilboard: a blank thinner than stated cuts shallower dadoes, a thicker one cuts deeper.
  Measure the blank first: 12.0 mm (0.472 in) for J12 jobs, 6.35 mm (0.250 in) for J6,
  7.0 mm (0.276 in) for J7_SlatStrips, 8.0 mm (0.315 in) for J7_SlatMat (7 mm wood + 1 mm canvas;
  the V-grooves stop at Z 1.2 mm = canvas + 0.2, so measure the canvas: if it is not 1.0 mm,
  change CanvasT in the model's Dims and rebuild J7_SlatMat).
  Through cuts go to Z -0.2 mm (-0.0079 in) into the spoilboard.
  X0 Y0 = FRONT-LEFT corner of the blank. G54. Blank long side along X, grain along X.
  Safe Z: blank top + 5 mm.
  Clamp outside the blank or screw in the corners: parts sit 12 mm from the blank edges
  (10 mm on the slat-strip blank's long edges).

BLANKS (finished, flat - see cutlist_ash_boards.md for the strips)
  J12_BoxSides      726 x 355 x 12 mm   (28.59 x 13.98 x 0.472 in)   P1a, exact 726.2 x 355.2
  J12_BoxBackTop    949 x 344 x 12 mm   (37.35 x 13.54 x 0.472 in)   P1b, exact 948.6 x 343.8
  J12_Shelf         468 x 353 x 12 mm   (18.41 x 13.91 x 0.472 in)   P1c, exact 467.6 x 353.2
  J12_Drawer        810 x 249 x 12 mm   (31.90 x  9.82 x 0.472 in)   P2a, exact 810.2 x 249.4
  J12_SlicingBoard  427 x 314 x 12 mm   (16.80 x 12.37 x 0.472 in)   P2b, exact 426.6 x 314.2, grain across the slots
  J6_DrawerBottom   434 x 321 x 6.35 mm (17.07 x 12.65 x 0.250 in)   P3, exact 433.6 x 321.2
  J7_SlatStrips     464 x 104 x 7 mm    (18.25 x  4.09 x 0.276 in)   P4, x6 pieces of board D, NOT glued
  J7_SlatMat        464 x 288 x 8 mm    (18.25 x 11.34 x 0.315 in)   P5, 3 strips of D glued + canvas
  The model (BreadBox_param_v2.FCStd) is design only. The jobs hold shape copies of the parts, not
  live links: rebuild after changing Dims (see below).
  Gaps: 12 mm to the blank edge (10 mm on J12_BoxSides' long edges). Between two parts the gap is 49.4 mm = 1 in + 2 tab widths, which
  leaves at least 1 in of solid wood between the two cutter paths. Slat strips are 12 mm apart.
  Board crosscuts are 4 in longer than these blanks (2 in spare each end), except the 19 in slat
  pieces, which are cut after board D is planed; see cutlist_ash_boards.md.

LAYOUT (lower-left corner of each part, mm from X0 Y0; grain along X)
  J12_BoxSides     SideLeft (12, 10)  SideRight (387.8, 10)        sides end to end, grain up the side
  J12_BoxBackTop   Back (12, 12)  Top (493, 12)                  Back grain left to right
  J12_Shelf        Shelf (12, 12)
  J12_Drawer       DrawerFront (12, 12)  DrawerBack (12, 149.4)  DrawerSideL (489, 12)  DrawerSideR (489, 149.4)
  J12_SlicingBoard SlicingBoard (12, 12)                        grain left to right, across the slots
  J6_DrawerBottom  DrawerBottom (12, 12)
  J7_SlatStrips    Strip01 (12, 10)  Strip02 (12, 34)  Strip03 (12, 58)  Strip04 (12, 82)   each 440 x 12
  J7_SlatMat       Mat (12, 12), 440 x 264; V-grooves at Y 24, 36 ... 264 (every 12 mm), past both mat ends
  Machined face up on every panel part; no flips. The machined face is the INSIDE face (the Top's
  underside), so put the best show face DOWN on the spoilboard. Slat strips: either face up.
  Slat mat: CANVAS DOWN; the wood face up becomes the outside of the door, with a small V at
  every joint.

SLAT MAT (J7_SlatMat, method A) - HOLD-DOWN AND STEPS
  1. Glue up 3 strips of board D (23 in), plane to 7.0 mm, trim to 464 x 288 mm.
  2. Glue canvas (about 1 mm cotton duck or linen) over the whole back with a thin, even coat of
     PVA or hide glue; roll it flat, weight it on a flat board until dry. Trim it flush.
  3. Canvas DOWN on the spoilboard. NO TABS: hold it with double-sided tape under the whole mat,
     plus clamps or screws in the margins OUTSIDE the trim line (more than 12 mm from the mat
     edges): the trim cuts at X 12 to 452 and Y 12 to 276 (plus the cutter).
  4. Load T3 (30 deg V-bit), zero Z on the spoilboard, run 01: 21 V-grooves, 4 passes of 1.7 mm,
     back and forth, each entering and leaving in the waste past the mat ends. Each V is 6.8 mm
     deep and 3.6 mm wide at the top; 0.2 mm of wood stays over the canvas.
  5. Load T2, re-zero Z, run 02 and 03: the trim to 440 x 264, down to Z 1.2 (wood only; the canvas
     and 0.2 mm of wood stay). Cut the canvas along the trim with a knife.
  6. Cut the canvas back 15 mm from each slat end (only wood runs in the grooves), then flex the
     mat joint by joint so the thin wood at each V breaks cleanly.

SLAT STRIPS (J7_SlatStrips, method B)
  Plane board D to 7.0 mm FULL LENGTH first, then crosscut six 19 in pieces (short pieces snipe).
  Run the job on each piece: 4 strips 440 x 12 x 7. Tabs: 4 per strip, 12 mm wide, 3 mm high; the
  tabs of neighbouring strips line up and join across the 12 mm channel (the two cutter paths in
  it overlap 0.35 mm). Cut the tabs, sand flush. 24 strips: pick the 22 straightest.
  Glue them face down, edge to edge, to canvas 410 x 264 mm, 15 mm in from each end.

RUN ORDER - run the files of a job in their NN order (each roughing file, then its _Finish file;
  pockets first, outside profiles last). Z = deepest Z from the spoilboard; min = estimate.
  Finish files run one full-depth climb pass on the walls (0.3 mm, 0.012 in).
J12_BoxSides (about 12 min)
  01_T2_Pocket_SideLeft_TambourGroove                      Z   7.0 mm ( 0.2756 in)   0.7 min
  02_T2_Pocket_SideLeft_TambourGroove_Finish               Z   7.0 mm ( 0.2756 in)   0.4 min
  03_T2_Pocket_SideLeft_TopRabbet                          Z   6.0 mm ( 0.2362 in)   1.1 min
  04_T2_Pocket_SideLeft_TopRabbet_Finish                   Z   6.0 mm ( 0.2362 in)   0.2 min
  05_T2_Pocket_SideLeft_ShelfDado                          Z   6.0 mm ( 0.2362 in)   1.2 min
  06_T2_Pocket_SideLeft_ShelfDado_Finish                   Z   6.0 mm ( 0.2362 in)   0.2 min
  07_T2_Pocket_SideRight_TambourGroove                     Z   7.0 mm ( 0.2756 in)   0.8 min
  08_T2_Pocket_SideRight_TambourGroove_Finish              Z   7.0 mm ( 0.2756 in)   0.4 min
  09_T2_Pocket_SideRight_ShelfDado                         Z   6.0 mm ( 0.2362 in)   1.2 min
  10_T2_Pocket_SideRight_ShelfDado_Finish                  Z   6.0 mm ( 0.2362 in)   0.3 min
  11_T2_Pocket_SideRight_TopRabbet                         Z   6.0 mm ( 0.2362 in)   1.1 min
  12_T2_Pocket_SideRight_TopRabbet_Finish                  Z   6.0 mm ( 0.2362 in)   0.3 min
  13_T2_Profile_SideLeft_outline                           Z  -0.2 mm (-0.0079 in)   1.6 min  8 tabs
  14_T2_Profile_SideLeft_outline_Finish                    Z  -0.2 mm (-0.0079 in)   0.5 min  8 tabs
  15_T2_Profile_SideRight_outline                          Z  -0.2 mm (-0.0079 in)   1.6 min  8 tabs
  16_T2_Profile_SideRight_outline_Finish                   Z  -0.2 mm (-0.0079 in)   0.6 min  8 tabs
J12_BoxBackTop (about 13 min)
  01_T2_Pocket_Back_ShelfDado                              Z   6.0 mm ( 0.2362 in)   1.8 min
  02_T2_Pocket_Back_ShelfDado_Finish                       Z   6.0 mm ( 0.2362 in)   0.3 min
  03_T2_Pocket_Top_LipRabbet                               Z   6.6 mm ( 0.2598 in)   2.8 min
  04_T2_Pocket_Top_LipRabbet_Finish                        Z   6.6 mm ( 0.2598 in)   0.7 min
  05_T2_Pocket_Top_LipEase                                 Z   2.9 mm ( 0.1152 in)   2.1 min
  06_T2_Pocket_Top_LipEase_Finish                          Z   2.9 mm ( 0.1152 in)   0.2 min
  07_T2_Profile_Back_outline                               Z  -0.2 mm (-0.0079 in)   1.8 min  8 tabs
  08_T2_Profile_Back_outline_Finish                        Z  -0.2 mm (-0.0079 in)   0.6 min  8 tabs
  09_T2_Profile_Top_outline                                Z  -0.2 mm (-0.0079 in)   1.7 min  8 tabs
  10_T2_Profile_Top_outline_Finish                         Z  -0.2 mm (-0.0079 in)   0.6 min  8 tabs
J12_Shelf (about 2 min)
  01_T2_Profile_Shelf_outline                              Z  -0.2 mm (-0.0079 in)   1.8 min  8 tabs
  02_T2_Profile_Shelf_outline_Finish                       Z  -0.2 mm (-0.0079 in)   0.6 min  8 tabs
J12_Drawer (about 21 min)
  01_T2_Pocket_DrawerFront_BoardRabbet                     Z   9.0 mm ( 0.3543 in)   1.0 min
  02_T2_Pocket_DrawerFront_BoardRabbet_Finish              Z   9.0 mm ( 0.3543 in)   0.3 min
  03_T2_Pocket_DrawerFront_BottomGrooveAndSideDados        Z   6.0 mm ( 0.2362 in)   2.9 min
  04_T2_Pocket_DrawerFront_BottomGrooveAndSideDados_Finish Z   6.0 mm ( 0.2362 in)   0.4 min
  05_T2_Pocket_DrawerBack_BoardRabbet                      Z   9.0 mm ( 0.3543 in)   1.0 min
  06_T2_Pocket_DrawerBack_BoardRabbet_Finish               Z   9.0 mm ( 0.3543 in)   0.3 min
  07_T2_Pocket_DrawerBack_BottomGroove                     Z   6.0 mm ( 0.2362 in)   0.9 min
  08_T2_Pocket_DrawerBack_BottomGroove_Finish              Z   6.0 mm ( 0.2362 in)   0.3 min
  09_T2_Pocket_DrawerSideL_BoardRabbet                     Z   9.0 mm ( 0.3543 in)   0.9 min
  10_T2_Pocket_DrawerSideL_BoardRabbet_Finish              Z   9.0 mm ( 0.3543 in)   0.3 min
  11_T2_Pocket_DrawerSideL_BottomGrooveAndBackDado         Z   6.0 mm ( 0.2362 in)   1.6 min
  12_T2_Pocket_DrawerSideL_BottomGrooveAndBackDado_Finish  Z   6.0 mm ( 0.2362 in)   0.4 min
  13_T2_Pocket_DrawerSideR_BoardRabbet                     Z   9.0 mm ( 0.3543 in)   0.9 min
  14_T2_Pocket_DrawerSideR_BoardRabbet_Finish              Z   9.0 mm ( 0.3543 in)   0.3 min
  15_T2_Pocket_DrawerSideR_BottomGrooveAndBackDado         Z   6.0 mm ( 0.2362 in)   1.6 min
  16_T2_Pocket_DrawerSideR_BottomGrooveAndBackDado_Finish  Z   6.0 mm ( 0.2362 in)   0.4 min
  17_T2_Profile_DrawerFront_outline                        Z  -0.2 mm (-0.0079 in)   1.4 min  8 tabs
  18_T2_Profile_DrawerFront_outline_Finish                 Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
  19_T2_Profile_DrawerBack_outline                         Z  -0.2 mm (-0.0079 in)   1.3 min  8 tabs
  20_T2_Profile_DrawerBack_outline_Finish                  Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
  21_T2_Profile_DrawerSideL_outline                        Z  -0.2 mm (-0.0079 in)   1.2 min  8 tabs
  22_T2_Profile_DrawerSideL_outline_Finish                 Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
  23_T2_Profile_DrawerSideR_outline                        Z  -0.2 mm (-0.0079 in)   1.3 min  8 tabs
  24_T2_Profile_DrawerSideR_outline_Finish                 Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
J12_SlicingBoard (about 20 min)
  01_T2_Pocket_SlicingBoard_Slots                          Z   2.2 mm ( 0.0882 in)  14.5 min   CHECK: deepest 2.240, operation final depth -0.2
  02_T2_Pocket_SlicingBoard_Slots_Finish                   Z  -0.2 mm (-0.0079 in)   3.2 min
  03_T2_Profile_SlicingBoard_outline                       Z  -0.2 mm (-0.0079 in)   1.7 min  8 tabs
  04_T2_Profile_SlicingBoard_outline_Finish                Z  -0.2 mm (-0.0079 in)   0.5 min  8 tabs
J6_DrawerBottom (about 2 min)
  01_T2_Profile_DrawerBottom_outline                       Z  -0.2 mm (-0.0079 in)   1.1 min  8 tabs
  02_T2_Profile_DrawerBottom_outline_Finish                Z  -0.2 mm (-0.0079 in)   0.5 min  8 tabs
J7_SlatStrips (about 5 min, per blank; run it on 6 blanks)
  01_T2_Profile_Strip01_outline                            Z  -0.2 mm (-0.0079 in)   0.8 min  4 tabs
  02_T2_Profile_Strip01_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.4 min  4 tabs
  03_T2_Profile_Strip02_outline                            Z  -0.2 mm (-0.0079 in)   0.8 min  4 tabs
  04_T2_Profile_Strip02_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.4 min  4 tabs
  05_T2_Profile_Strip03_outline                            Z  -0.2 mm (-0.0079 in)   0.8 min  4 tabs
  06_T2_Profile_Strip03_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.4 min  4 tabs
  07_T2_Profile_Strip04_outline                            Z  -0.2 mm (-0.0079 in)   0.8 min  4 tabs
  08_T2_Profile_Strip04_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.4 min  4 tabs
J7_SlatMat (about 27 min)
  01_T3_VGroove_Mat_joints                                 Z   1.2 mm ( 0.0472 in)  25.2 min  T3 V-bit: CHANGE TOOL
  02_T2_Profile_Mat_trim                                   Z   1.2 mm ( 0.0472 in)   1.0 min  T2: CHANGE TOOL back
  03_T2_Profile_Mat_trim_Finish                            Z   1.2 mm ( 0.0472 in)   0.5 min
TOTALS: box and drawer jobs about 70 min. Slats: method B, J7_SlatStrips on 6 blanks, about 30 min;
  method A, J7_SlatMat, about 27 min. Run only ONE slat job. Whole box about 100 min (B) or 97 min (A).

PASSES (full table: cam\cam_passes.md, from cam\cam_passes.py)
  Roughing: 5 deg ramp entry (along the cut), leaves 0.3 mm (0.012 in) on the walls.
    Pockets: offset clearing, 40% stepover (0.100 in), climb, 3.175 mm (0.125 in) per pass.
    Tambour groove (8.4 mm pocket): 2.5 mm per pass. Slots and grooves 7.2 mm wide or less: 2.54 mm
    (0.100 in) per pass; the 6.6 mm grooves and slots can only leave 0.10 mm, the LipEase 0.20 mm.
    Profiles: outside, CW (climb), equal passes of at most 5.08 mm (0.200 in).
  Finish: one full-depth wall pass per pocket and profile, climb, plunging in the cleared cut.
  V-grooves (T3): straight lines, 4 equal passes of 1.7 mm, back and forth.
  Adaptive clearing is not used.

TABS: 8 per panel part, 12 mm wide (0.47 in). 6 mm high on the 12 mm parts (tab top Z 5.8 mm,
  0.228 in); 3 mm high on the 6.35 mm drawer bottom (tab top Z 2.8 mm). The finish pass lifts over
  the same tabs. They start evenly spaced round each outline, clear of the corners; where two parts
  face each other, the tabs are slid along the straight runs so no tab is within 38 mm (1.5 in) of
  a tab of the other part (cam\tab_spacing.py). Outer-edge tabs are not moved.
  Slat strips: 4 per strip, 3 mm high (tab top Z 2.8), NOT staggered (they join across the channel).
  Slat mat: none. Cut free, sand flush.

CHECKED (cam\check_nc.py -> per_op\check_report.txt): every file has G20 and no G21/G43/G49, only
the tool its name says (T2, or T3 for the V-grooves), M3 S18000, M30 at the end; every cutter
position is inside the blank; the deepest Z matches the operation; no cutting move touches a
finished part (sampled every 1.5 mm); no rapid across the blank below its top; every profile reaches
its tab top. V-grooves: never below canvas + 0.2 mm, deepest exactly that, one groove on every slat
joint, each running past both mat ends. Per job it also reports the solid wood left between
neighbouring parts and the distance between the nearest tabs of two parts.
Result: 1 file(s) NOT OK:
  01_T2_Pocket_SlicingBoard_Slots                  deepest Z   2.240 mm (0.0882 in)  passes 11.949/11.816/11.684/11.551/11.418/11.286/11.153/11.02/10.888/10.755/10.622/10.489/10.357/10.224/10.091/9.959/9.826/9.693/9.561/9.425/9.289/9.154/9.018/8.883/8.747/8.611/8.476/8.34/8.204/8.069/7.933/7.798/7.662/7.526/7.391/7.255/7.12/6.984/6.849/6.713/6.578/6.442/6.307/6.171/6.036/5.9/5.765/5.629/5.494/5.359/5.223/5.088/4.952/4.817/4.681/4.546/4.41/4.274/4.139/4.003/3.868/3.732/3.596/3.461/3.325/3.19/3.054/2.918/2.783/2.647/2.511/2.376/2.24   14.5 min  deepest 2.240, operation final depth -0.2

DONE BY HAND (a flat 1/4 in bit from above cannot make these)
  - Slicing board: 2.5 mm x 45 deg ease on the underside of its 4 round corners (BoardCornerEase).
    It clears the round ends of the stopped rabbets in the drawer sides and back. File or sand it.
  - Canvas: glue it on (method B: to the strips; method A: before the job) and cut it back 15 mm
    from the slat ends.
  - Crumb tray (sheet metal); pull and handle (round bar) and their post holes.

INSIDE CORNERS are R3.175 (the bit radius). The model already allows for them:
  - The Shelf tongues stop 6.5 mm short of the front ends of their stopped dadoes (JointEase).
  - The Top's lip is relieved underneath for 6.5 mm at its front ends (LipEase) to clear the round
    bottom corner at the front end of each side rabbet; the top surface stays flush and whole.
  - Side dadoes run 3.5 mm past the back panel joint (DadoRunout), hidden behind the back.
  - The groove ends stop clear of the slats' path (their floor sits a bit radius lower).
  - Slicing board corners R5 plus the underside ease above.
  No chisel work is needed at the stopped ends.

OPTIONAL: a surfacing job (flatten a glued-up panel on the CNC with a wide bit) is not included.
  Ask for it if the planer can't take a panel.

REBUILD AFTER A MODEL CHANGE
  In FreeCAD, with BreadBox_param_v2 open (the script opens or creates BreadBox_CAM_12mm):
    import sys; sys.path.insert(0, r"D:\projects\breadbox\cam")
    import build_cam_12mm as C; C.build_all()
    exec(open(r"D:\projects\breadbox\cam\post_per_op.py").read())
    exec(open(r"D:\projects\breadbox\cam\check_nc.py").read())
    import cam_ops_dump; cam_ops_dump.run()
  Then (plain Python): python cam\cam_passes.py; python cam\readme_cam_write.py rewrites this sheet from README_CAM.tmpl.
  If the rebuild stops with "label ... is taken", save, close and reopen the document, then rerun.
  J7_SlatMat creates its operations before it adds T3: with two tool controllers in a job, FreeCAD
  asks which one to use for every new operation, and that dialog stalls a script.
  Posting from the CAM menu works too, with each job's own settings (OrderOutputBy Operation,
  SplitOutput, output D:\projects\breadbox\cam\param_v2\per_op\%j.nc); FreeCAD then adds -1, -2 ...
  to the file names, which post_per_op.py leaves off.

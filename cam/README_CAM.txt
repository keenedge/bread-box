BREAD BOX CAM - 12 mm ash, Onefinity Elite Foreman (48x48), Masso G3       (2026-12-10, branch fit-glued-panels: box 394.5 W x 249.2 D x 332.5 H on the panels already glued; 8.4 mm tambour groove; 19 plain 7 x 12 slats on canvas, stored flat under the Top when open)

CURRENT FILES: cam\param_v2\per_op\   one .nc file per operation, inches (G20), 69 files.
CAM FILE:      cam\param_v2\BreadBox_CAM_12mm.FCStd   (8 jobs: J12_BoxSides, J12_BoxBackTop, J12_Shelf,
               J12_Drawer, J12_SlicingBoard, J6_DrawerBottom, J7_SlatStrips, J7_SlatMat)
SLATS: two CNC methods; make the slats ONE way:
  J7_SlatStrips (method B) - loose strips from board D planed to 7 mm, 4 per blank, run on 6 blanks.
  J7_SlatMat    (method A) - a glued-up 7 mm mat with canvas glued under it, V-grooved into slats.
PANELS: P1a to P3 are ALREADY glued and planed. Each job's stock is Max's measured panel, put on the
  CNC untrimmed; the parts are centred on it, 3/8 in (9.5 mm) apart, at least 3/8 in from the long
  edges and 1 in from the ends (on the back/top panel the cut may come to 1/4 in from the ends, Max). At 3/8 in the two cutter paths between parts overlap, so tabs sit
  only on edges that face the panel edge. MEASURE each panel first: if it is smaller than listed,
  rebuild (PANELS_IN in build_cam_12mm.py) before cutting.
TOP / BACK JOINT: the Top (199 deep) and laps the Back: its underside is
  rabbeted 5.4 mm on the ends and back, leaving a 6.6 mm lip that sits in rabbets along the top
  of the sides and over the Back's top edge. The Back stops 6.6 mm under the top (325.9 high).
BACK / SIDES JOINT (same as the Top): each side has a 6.6 mm wide x 6 mm deep rabbet along its back
  edge, full height; the Back's ends are rabbeted 5.4 mm on the inside face, leaving a 6.6 mm lip
  that reaches 6 mm into each side. The Back's shelf dado runs through both lips.
TAMBOUR GROOVE: 8.4 mm wide x 5 mm deep, cleared as a pocket (2.5 mm passes) plus a finish pass.
  The groove runs up the front, over the front bend (path R20) and straight back under the Top, ending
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
  J12_BoxSides      800 x 292 x 12 mm   (31.5 x 11.5 x 0.472 in)     P1a, glued panel as measured
  J12_BoxBackTop    800 x 368 x 12 mm   (31.5 x 14.5 x 0.472 in)     P1b, glued panel as measured
  J12_Shelf         470 x 267 x 12 mm   (18.5 x 10.5 x 0.472 in)     P1c, glued panel as measured
  J12_Drawer        686 x 292 x 12 mm   (27.0 x 11.5 x 0.472 in)     P2a, glued panel as measured
  J12_SlicingBoard  305 x 368 x 12 mm   (12.0 x 14.5 x 0.472 in)     P2b, glued panel as measured, grain along the slots
  J6_DrawerBottom   457 x 279 x 6.35 mm (18.0 x 11.0 x 0.250 in)     P3, glued panel as measured
  J7_SlatStrips     403 x 104 x 7 mm    (15.85 x 4.09 x 0.276 in)    P4, x5 pieces of board D, NOT glued
  J7_SlatMat        403 x 252 x 8 mm    (15.85 x 9.92 x 0.315 in)    P5, 3 strips of D glued + canvas
  The model (BreadBox_param_v2.FCStd) is design only. The jobs hold shape copies of the parts, not
  live links: rebuild after changing Dims (see below).
  Gaps on P1a to P3: 9.5 mm (3/8 in) between parts, parts centred on the panel. Slat jobs: 12 mm
  to the blank edge. Slat strips are 12 mm apart.
  Board crosscuts are 4 in longer than these blanks (2 in spare each end), except the 16.5 in slat
  pieces, which are cut after board D is planed; see cutlist_ash_boards.md.

LAYOUT (lower-left corner of each part, mm from X0 Y0; grain along X)
  J12_BoxSides     sides end to end, grain up the side (positions: panels_layout.pdf / cam_ops.json)
  J12_BoxBackTop   see panels_layout.pdf page 3     Top centred beside the Back; Back grain left to right
  J12_Shelf        Shelf, centred
  J12_Drawer       DrawerFront and DrawerBack left, DrawerSideL/R right, centred
  J12_SlicingBoard SlicingBoard, centred                       grain front to back, along the slots
  J6_DrawerBottom  DrawerBottom, centred
  J7_SlatStrips    Strip01 (12, 10)  Strip02 (12, 34)  Strip03 (12, 58)  Strip04 (12, 82)   each 379 x 12
  J7_SlatMat       Mat (12, 12), 379 x 228; V-grooves at Y 24, 36 ... 228 (every 12 mm), past both mat ends
  Machined face up on every panel part; no flips. The machined face is the INSIDE face (the Top's
  underside), so put the best show face DOWN on the spoilboard. Slat strips: either face up.
  Slat mat: CANVAS DOWN; the wood face up becomes the outside of the door, with a small V at
  every joint.

SLAT MAT (J7_SlatMat, method A) - HOLD-DOWN AND STEPS
  1. Glue up 3 strips of board D, plane to 7.0 mm, trim to 403 x 252 mm.
  2. Glue canvas (about 1 mm cotton duck or linen) over the whole back with a thin, even coat of
     PVA or hide glue; roll it flat, weight it on a flat board until dry. Trim it flush.
  3. Canvas DOWN on the spoilboard. NO TABS: hold it with double-sided tape under the whole mat,
     plus clamps or screws in the margins OUTSIDE the trim line (more than 12 mm from the mat
     edges): the trim cuts at X 12 to 391 and Y 12 to 240 (plus the cutter).
  4. Load T3 (30 deg V-bit), zero Z on the spoilboard, run 01: 18 V-grooves, 4 passes of 1.7 mm,
     back and forth, each entering and leaving in the waste past the mat ends. Each V is 6.8 mm
     deep and 3.6 mm wide at the top; 0.2 mm of wood stays over the canvas.
  5. Load T2, re-zero Z, run 02 and 03: the trim to 379 x 228, down to Z 1.2 (wood only; the canvas
     and 0.2 mm of wood stay). Cut the canvas along the trim with a knife.
  6. Cut the canvas back 15 mm from each slat end (only wood runs in the grooves), then flex the
     mat joint by joint so the thin wood at each V breaks cleanly.

SLAT STRIPS (J7_SlatStrips, method B)
  Plane board D to 7.0 mm FULL LENGTH first, then crosscut five 16.5 in pieces (short pieces snipe).
  Run the job on each piece: 4 strips 379 x 12 x 7. Tabs: 4 per strip, 12 mm wide, 3 mm high; the
  tabs of neighbouring strips line up and join across the 12 mm channel (the two cutter paths in
  it overlap 0.35 mm). Cut the tabs, sand flush. 20 strips: pick the 19 straightest.
  Glue them face down, edge to edge, to canvas 349 x 228 mm, 15 mm in from each end.

RUN ORDER - run the files of a job in their NN order (each roughing file, then its _Finish file;
  pockets first, outside profiles last). Z = deepest Z from the spoilboard; min = estimate.
  Finish files run one full-depth climb pass on the walls (0.3 mm, 0.012 in).
J12_BoxSides (about 11 min)
  01_T2_Pocket_SideLeft_TambourGroove                      Z   7.0 mm ( 0.2756 in)   0.7 min
  02_T2_Pocket_SideLeft_TambourGroove_Finish               Z   7.0 mm ( 0.2756 in)   0.3 min
  03_T2_Pocket_SideLeft_ShelfDadoAndBackRabbetAndTopRabbet Z   6.0 mm ( 0.2362 in)   2.0 min
  04_T2_Pocket_SideLeft_ShelfDadoAndBackRabbetAndTopRabbet_Finish Z   6.0 mm ( 0.2362 in)   0.5 min
  05_T2_Pocket_SideRight_TambourGroove                     Z   7.0 mm ( 0.2756 in)   0.7 min
  06_T2_Pocket_SideRight_TambourGroove_Finish              Z   7.0 mm ( 0.2756 in)   0.4 min
  07_T2_Pocket_SideRight_ShelfDadoAndBackRabbetAndTopRabbet Z   6.0 mm ( 0.2362 in)   2.2 min
  08_T2_Pocket_SideRight_ShelfDadoAndBackRabbetAndTopRabbet_Finish Z   6.0 mm ( 0.2362 in)   0.6 min
  09_T2_Profile_SideLeft_outline                           Z  -0.2 mm (-0.0079 in)   1.5 min  8 tabs
  10_T2_Profile_SideLeft_outline_Finish                    Z  -0.2 mm (-0.0079 in)   0.5 min  8 tabs
  11_T2_Profile_SideRight_outline                          Z  -0.2 mm (-0.0079 in)   1.5 min  8 tabs
  12_T2_Profile_SideRight_outline_Finish                   Z  -0.2 mm (-0.0079 in)   0.5 min  8 tabs
J12_BoxBackTop (about 16 min)
  01_T2_Pocket_Back_EndRabbetAndShelfDado                  Z   6.6 mm ( 0.2598 in)   1.4 min
  02_T2_Pocket_Back_EndRabbetAndShelfDado_Finish           Z   6.6 mm ( 0.2598 in)   0.2 min
  03_T2_Pocket_Back_EndRabbet                              Z   6.6 mm ( 0.2598 in)   2.0 min
  04_T2_Pocket_Back_EndRabbet_Finish                       Z   6.6 mm ( 0.2598 in)   0.4 min
  05_T2_Pocket_Back_ShelfDado                              Z   6.0 mm ( 0.2362 in)   1.7 min
  06_T2_Pocket_Back_ShelfDado_Finish                       Z   6.0 mm ( 0.2362 in)   0.3 min
  07_T2_Pocket_Top_LipRabbet                               Z   6.6 mm ( 0.2598 in)   2.5 min
  08_T2_Pocket_Top_LipRabbet_Finish                        Z   6.6 mm ( 0.2598 in)   0.6 min
  09_T2_Pocket_Top_LipEase                                 Z   2.9 mm ( 0.1152 in)   2.1 min
  10_T2_Pocket_Top_LipEase_Finish                          Z   2.9 mm ( 0.1152 in)   0.2 min
  11_T2_Profile_Back_outline                               Z  -0.2 mm (-0.0079 in)   1.7 min  8 tabs
  12_T2_Profile_Back_outline_Finish                        Z  -0.2 mm (-0.0079 in)   0.6 min  8 tabs
  13_T2_Profile_Top_outline                                Z  -0.2 mm (-0.0079 in)   1.6 min  8 tabs
  14_T2_Profile_Top_outline_Finish                         Z  -0.2 mm (-0.0079 in)   0.5 min  8 tabs
J12_Shelf (about 2 min)
  01_T2_Profile_Shelf_outline                              Z  -0.2 mm (-0.0079 in)   1.6 min  8 tabs
  02_T2_Profile_Shelf_outline_Finish                       Z  -0.2 mm (-0.0079 in)   0.5 min  8 tabs
J12_Drawer (about 18 min)
  01_T2_Pocket_DrawerFront_BoardRabbet                     Z   9.0 mm ( 0.3543 in)   0.9 min
  02_T2_Pocket_DrawerFront_BoardRabbet_Finish              Z   9.0 mm ( 0.3543 in)   0.3 min
  03_T2_Pocket_DrawerFront_BottomGrooveAndSideDados        Z   6.0 mm ( 0.2362 in)   2.7 min
  04_T2_Pocket_DrawerFront_BottomGrooveAndSideDados_Finish Z   6.0 mm ( 0.2362 in)   0.4 min
  05_T2_Pocket_DrawerBack_BoardRabbet                      Z   9.0 mm ( 0.3543 in)   0.9 min
  06_T2_Pocket_DrawerBack_BoardRabbet_Finish               Z   9.0 mm ( 0.3543 in)   0.3 min
  07_T2_Pocket_DrawerBack_BottomGroove                     Z   6.0 mm ( 0.2362 in)   0.8 min
  08_T2_Pocket_DrawerBack_BottomGroove_Finish              Z   6.0 mm ( 0.2362 in)   0.3 min
  09_T2_Pocket_DrawerSideL_BoardRabbet                     Z   9.0 mm ( 0.3543 in)   0.8 min
  10_T2_Pocket_DrawerSideL_BoardRabbet_Finish              Z   9.0 mm ( 0.3543 in)   0.3 min
  11_T2_Pocket_DrawerSideL_BottomGrooveAndBackDado         Z   6.0 mm ( 0.2362 in)   1.5 min
  12_T2_Pocket_DrawerSideL_BottomGrooveAndBackDado_Finish  Z   6.0 mm ( 0.2362 in)   0.3 min
  13_T2_Pocket_DrawerSideR_BoardRabbet                     Z   9.0 mm ( 0.3543 in)   0.7 min
  14_T2_Pocket_DrawerSideR_BoardRabbet_Finish              Z   9.0 mm ( 0.3543 in)   0.3 min
  15_T2_Pocket_DrawerSideR_BottomGrooveAndBackDado         Z   6.0 mm ( 0.2362 in)   1.5 min
  16_T2_Pocket_DrawerSideR_BottomGrooveAndBackDado_Finish  Z   6.0 mm ( 0.2362 in)   0.3 min
  17_T2_Profile_DrawerFront_outline                        Z  -0.2 mm (-0.0079 in)   1.3 min  8 tabs
  18_T2_Profile_DrawerFront_outline_Finish                 Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
  19_T2_Profile_DrawerBack_outline                         Z  -0.2 mm (-0.0079 in)   1.2 min  8 tabs
  20_T2_Profile_DrawerBack_outline_Finish                  Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
  21_T2_Profile_DrawerSideL_outline                        Z  -0.2 mm (-0.0079 in)   1.1 min  8 tabs
  22_T2_Profile_DrawerSideL_outline_Finish                 Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
  23_T2_Profile_DrawerSideR_outline                        Z  -0.2 mm (-0.0079 in)   1.1 min  8 tabs
  24_T2_Profile_DrawerSideR_outline_Finish                 Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
J12_SlicingBoard (about 15 min)
  01_T2_Pocket_SlicingBoard_Slots                          Z  -0.2 mm (-0.0079 in)  11.4 min
  02_T2_Pocket_SlicingBoard_Slots_Finish                   Z  -0.2 mm (-0.0079 in)   1.9 min
  03_T2_Profile_SlicingBoard_outline                       Z  -0.2 mm (-0.0079 in)   1.4 min  8 tabs
  04_T2_Profile_SlicingBoard_outline_Finish                Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
J6_DrawerBottom (about 1 min)
  01_T2_Profile_DrawerBottom_outline                       Z  -0.2 mm (-0.0079 in)   0.9 min  8 tabs
  02_T2_Profile_DrawerBottom_outline_Finish                Z  -0.2 mm (-0.0079 in)   0.4 min  8 tabs
J7_SlatStrips (about 4 min, per blank; run it on 6 blanks)
  01_T2_Profile_Strip01_outline                            Z  -0.2 mm (-0.0079 in)   0.7 min  4 tabs
  02_T2_Profile_Strip01_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.3 min  4 tabs
  03_T2_Profile_Strip02_outline                            Z  -0.2 mm (-0.0079 in)   0.7 min  4 tabs
  04_T2_Profile_Strip02_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.3 min  4 tabs
  05_T2_Profile_Strip03_outline                            Z  -0.2 mm (-0.0079 in)   0.7 min  4 tabs
  06_T2_Profile_Strip03_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.3 min  4 tabs
  07_T2_Profile_Strip04_outline                            Z  -0.2 mm (-0.0079 in)   0.7 min  4 tabs
  08_T2_Profile_Strip04_outline_Finish                     Z  -0.2 mm (-0.0079 in)   0.3 min  4 tabs
J7_SlatMat (about 20 min)
  01_T3_VGroove_Mat_joints                                 Z   1.2 mm ( 0.0472 in)  18.7 min  T3 V-bit: CHANGE TOOL
  02_T2_Profile_Mat_trim                                   Z   1.2 mm ( 0.0472 in)   0.9 min  T2: CHANGE TOOL back
  03_T2_Profile_Mat_trim_Finish                            Z   1.2 mm ( 0.0472 in)   0.4 min
TOTALS: box and drawer jobs about 63 min. Slats: method B, J7_SlatStrips on 6 blanks, about 24 min;
  method A, J7_SlatMat, about 20 min. Run only ONE slat job. Whole box about 87 min (B) or 83 min (A).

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
  the same tabs. They start evenly spaced round each outline, clear of the corners. On the measured panels the
  parts are only 3/8 in apart, so NO tab sits on an edge that faces another part (both cutter paths
  clear that channel): all 8 go on the edges facing the panel edge, then are slid along straight
  runs to stay 38 mm (1.5 in) from a tab of the other part (cam\tab_spacing.py).
  Slat strips: 4 per strip, 3 mm high (tab top Z 2.8), NOT staggered (they join across the channel).
  Slat mat: none. Cut free, sand flush.

CHECKED (cam\check_nc.py -> per_op\check_report.txt): every file has G20 and no G21/G43/G49, only
the tool its name says (T2, or T3 for the V-grooves), M3 S18000, M30 at the end; every cutter
position is inside the blank; the deepest Z matches the operation; no cutting move touches a
finished part (sampled every 1.5 mm); no rapid across the blank below its top; every profile reaches
its tab top. V-grooves: never below canvas + 0.2 mm, deepest exactly that, one groove on every slat
joint, each running past both mat ends. Per job it also reports the solid wood left between
neighbouring parts and the distance between the nearest tabs of two parts.
Result (2026-12-04): all 69 files OK.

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

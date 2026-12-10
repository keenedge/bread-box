(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-10 12:51:43.981091)
(Begin preamble)
G17 G54 G40 G80 G90 G94 G20
G0 Z0.6693
(Begin operation: Fixture)
(Machine units: in/min)
G54
(Finish operation: Fixture)
(Begin operation: T2 1/4in DOWNCUT J12_Drawer)
(Machine units: in/min)
(T2 1/4in DOWNCUT J12_Drawer)
(Begin toolchange)
M5
T2 M6
M3 S18000
(Finish operation: T2 1/4in DOWNCUT J12_Drawer)
(Begin operation: 02_T2_Pocket_DrawerFront_BoardRabbet_Finish)
(Machine units: in/min)
(02_T2_Pocket_DrawerFront_BoardRabbet_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X15.6348 Y2.4857
G0 Z0.5906
G1 X15.6348 Y2.4857 Z0.3543 F35.0000
G2 X15.5433 Y2.4454 Z0.3543 I-0.0911 J0.0828 F145.0000
G1 X2.2953 Y2.4454 Z0.3543 F145.0000
G2 X2.2037 Y2.4857 Z0.3543 I-0.0005 J0.1230 F145.0000
G1 X2.2037 Y2.0064 Z0.3543 F145.0000
G1 X15.6348 Y2.0064 Z0.3543 F145.0000
G1 X15.6348 Y2.4857 Z0.3543 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 02_T2_Pocket_DrawerFront_BoardRabbet_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

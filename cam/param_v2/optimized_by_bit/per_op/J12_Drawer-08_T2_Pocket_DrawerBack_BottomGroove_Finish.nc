(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-10 12:51:44.003091)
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
(Begin operation: 08_T2_Pocket_DrawerBack_BottomGroove_Finish)
(Machine units: in/min)
(08_T2_Pocket_DrawerBack_BottomGroove_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X15.5167 Y6.3489
G0 Z0.5906
G1 X15.5167 Y6.3489 Z0.2362 F35.0000
G2 X15.4252 Y6.3086 Z0.2362 I-0.0911 J0.0828 F145.0000
G1 X1.7047 Y6.3086 Z0.2362 F145.0000
G2 X1.6132 Y6.3489 Z0.2362 I-0.0005 J0.1230 F145.0000
G1 X1.6132 Y6.2584 Z0.2362 F145.0000
G2 X1.7047 Y6.2987 Z0.2362 I0.0911 J-0.0828 F145.0000
G1 X15.4252 Y6.2987 Z0.2362 F145.0000
G2 X15.5167 Y6.2584 Z0.2362 I0.0005 J-0.1230 F145.0000
G1 X15.5167 Y6.3489 Z0.2362 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 08_T2_Pocket_DrawerBack_BottomGroove_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

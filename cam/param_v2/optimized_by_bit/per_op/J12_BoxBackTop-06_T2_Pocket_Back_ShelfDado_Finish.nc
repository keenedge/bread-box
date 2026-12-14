(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-10 12:51:43.846037)
(Begin preamble)
G17 G54 G40 G80 G90 G94 G20
G0 Z0.6693
(Begin operation: Fixture)
(Machine units: in/min)
G54
(Finish operation: Fixture)
(Begin operation: T2 1/4in DOWNCUT J12_BoxBackTop)
(Machine units: in/min)
(T2 1/4in DOWNCUT J12_BoxBackTop)
(Begin toolchange)
M5
T2 M6
M3 S18000
(Finish operation: T2 1/4in DOWNCUT J12_BoxBackTop)
(Begin operation: 06_T2_Pocket_Back_ShelfDado_Finish)
(Machine units: in/min)
(06_T2_Pocket_Back_ShelfDado_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X15.6540 Y4.7657
G0 Z0.5906
G1 X15.6540 Y4.7657 Z0.2362 F35.0000
G2 X15.5625 Y4.7254 Z0.2362 I-0.0911 J0.0828 F145.0000
G1 X0.5034 Y4.7254 Z0.2362 F145.0000
G2 X0.4119 Y4.7657 Z0.2362 I-0.0005 J0.1230 F145.0000
G1 X0.4119 Y4.4627 Z0.2362 F145.0000
G2 X0.5034 Y4.5030 Z0.2362 I0.0911 J-0.0828 F145.0000
G1 X15.5625 Y4.5030 Z0.2362 F145.0000
G2 X15.6540 Y4.4627 Z0.2362 I0.0005 J-0.1230 F145.0000
G1 X15.6540 Y4.7657 Z0.2362 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 06_T2_Pocket_Back_ShelfDado_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

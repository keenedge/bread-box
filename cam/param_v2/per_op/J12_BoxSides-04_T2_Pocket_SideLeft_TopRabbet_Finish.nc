(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-10 11:40:54.758604)
(Begin preamble)
G17 G54 G40 G80 G90 G94 G20
G0 Z0.6693
(Begin operation: Fixture)
(Machine units: in/min)
G54
(Finish operation: Fixture)
(Begin operation: T2 1/4in flat J12_BoxSides)
(Machine units: in/min)
(T2 1/4in flat J12_BoxSides)
(Begin toolchange)
M5
T2 M6
M3 S18000
(Finish operation: T2 1/4in flat J12_BoxSides)
(Begin operation: 04_T2_Pocket_SideLeft_TopRabbet_Finish)
(Machine units: in/min)
(04_T2_Pocket_SideLeft_TopRabbet_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X15.6540 Y8.6017
G0 Z0.5906
G1 X15.6540 Y8.6017 Z0.2362 F35.0000
G2 X15.5625 Y8.5615 Z0.2362 I-0.0912 J0.0834 F145.0000
G1 X15.4277 Y8.5615 Z0.2362 F145.0000
G1 X15.4277 Y0.8450 Z0.2362 F145.0000
G2 X15.3874 Y0.7534 Z0.2362 I-0.1230 J-0.0005 F145.0000
G1 X15.6540 Y0.7534 Z0.2362 F145.0000
G1 X15.6540 Y8.6017 Z0.2362 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 04_T2_Pocket_SideLeft_TopRabbet_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

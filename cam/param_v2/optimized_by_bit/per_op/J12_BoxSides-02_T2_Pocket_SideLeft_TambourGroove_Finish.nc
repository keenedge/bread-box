(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-10 12:51:43.771514)
(Begin preamble)
G17 G54 G40 G80 G90 G94 G20
G0 Z0.6693
(Begin operation: Fixture)
(Machine units: in/min)
G54
(Finish operation: Fixture)
(Begin operation: T2 1/4in DOWNCUT J12_BoxSides)
(Machine units: in/min)
(T2 1/4in DOWNCUT J12_BoxSides)
(Begin toolchange)
M5
T2 M6
M3 S18000
(Finish operation: T2 1/4in DOWNCUT J12_BoxSides)
(Begin operation: 02_T2_Pocket_SideLeft_TambourGroove_Finish)
(Machine units: in/min)
(02_T2_Pocket_SideLeft_TambourGroove_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X14.3295 Y9.9729
G0 Z0.5906
G1 X14.3295 Y9.9729 Z0.2756 F35.0000
G3 X13.7499 Y10.2540 Z0.2756 I-0.6961 J-0.6973 F145.0000
G3 X13.5937 Y10.2623 Z0.2756 I-0.1346 J-1.0623 F145.0000
G1 X6.4877 Y10.2623 Z0.2756 F145.0000
G1 X6.4877 Y10.1816 Z0.2756 F145.0000
G1 X13.5940 Y10.1816 Z0.2756 F145.0000
G2 X13.7574 Y10.1721 Z0.2756 I0.0012 J-1.3948 F145.0000
G2 X14.5379 Y9.2758 Z0.2756 I-0.1252 J-0.8969 F145.0000
G1 X14.5379 Y1.4818 Z0.2756 F145.0000
G1 X14.6186 Y1.4818 Z0.2756 F145.0000
G1 X14.6186 Y9.2741 Z0.2756 F145.0000
G3 X14.3295 Y9.9729 Z0.2756 I-0.9853 J0.0015 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 02_T2_Pocket_SideLeft_TambourGroove_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

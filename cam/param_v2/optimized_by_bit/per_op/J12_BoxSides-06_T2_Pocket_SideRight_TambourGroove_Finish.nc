(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-10 12:51:43.780514)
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
(Begin operation: 06_T2_Pocket_SideRight_TambourGroove_Finish)
(Machine units: in/min)
(06_T2_Pocket_SideRight_TambourGroove_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X28.0842 Y10.0182
G0 Z0.5906
G1 X28.0842 Y10.0182 Z0.2756 F35.0000
G1 X28.0034 Y10.0182 Z0.2756 F145.0000
G1 X28.0034 Y2.2242 Z0.2756 F145.0000
G2 X27.2249 Y1.3287 Z0.2756 I-0.9044 J0.0001 F145.0000
G2 X27.0595 Y1.3184 Z0.2756 I-0.1419 J0.9500 F145.0000
G1 X19.9532 Y1.3184 Z0.2756 F145.0000
G1 X19.9532 Y1.2377 Z0.2756 F145.0000
G1 X27.0593 Y1.2377 Z0.2756 F145.0000
G3 X27.2666 Y1.2531 Z0.2756 I0.0038 J1.3549 F145.0000
G3 X28.0842 Y2.2259 Z0.2756 I-0.1687 J0.9717 F145.0000
G1 X28.0842 Y10.0182 Z0.2756 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 06_T2_Pocket_SideRight_TambourGroove_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

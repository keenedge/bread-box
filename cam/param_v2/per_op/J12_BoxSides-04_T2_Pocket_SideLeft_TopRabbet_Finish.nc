(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-09 22:16:56.455603)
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
G0 X13.4144 Y9.5678
G0 Z0.5906
G1 X13.4144 Y9.5678 Z0.2362 F35.0000
G2 X13.3228 Y9.5276 Z0.2362 I-0.0911 J0.0830 F145.0000
G1 X13.1880 Y9.5276 Z0.2362 F145.0000
G1 X13.1880 Y0.3937 Z0.2362 F145.0000
G2 X13.1477 Y0.3022 Z0.2362 I-0.1230 J-0.0005 F145.0000
G1 X13.4144 Y0.3022 Z0.2362 F145.0000
G1 X13.4144 Y9.5678 Z0.2362 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 04_T2_Pocket_SideLeft_TopRabbet_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

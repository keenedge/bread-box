(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-09 22:16:56.452603)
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
(Begin operation: 02_T2_Pocket_SideLeft_TambourGroove_Finish)
(Machine units: in/min)
(02_T2_Pocket_SideLeft_TambourGroove_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X11.6704 Y12.3616
G0 Z0.5906
G1 X11.6704 Y12.3616 Z0.2756 F35.0000
G3 X11.6394 Y12.3874 Z0.2756 I-1.2978 J-1.5300 F145.0000
G3 X9.3849 Y13.1969 Z0.2756 I-2.2526 J-2.7296 F145.0000
G1 X4.4882 Y13.1969 Z0.2756 F145.0000
G1 X4.4882 Y13.1161 Z0.2756 F145.0000
G1 X9.3858 Y13.1161 Z0.2756 F145.0000
G2 X11.6686 Y12.2564 Z0.2756 I0.0011 J-3.4574 F145.0000
G2 X12.2982 Y10.8310 Z0.2756 I-1.2986 J-1.4254 F145.0000
G1 X12.2982 Y1.0305 Z0.2756 F145.0000
G1 X12.3789 Y1.0305 Z0.2756 F145.0000
G1 X12.3789 Y10.8298 Z0.2756 F145.0000
G3 X11.6704 Y12.3616 Z0.2756 I-2.0063 J0.0017 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 02_T2_Pocket_SideLeft_TambourGroove_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

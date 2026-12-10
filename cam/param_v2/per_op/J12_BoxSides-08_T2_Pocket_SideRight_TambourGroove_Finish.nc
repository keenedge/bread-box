(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-09 22:16:56.460603)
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
(Begin operation: 08_T2_Pocket_SideRight_TambourGroove_Finish)
(Machine units: in/min)
(08_T2_Pocket_SideRight_TambourGroove_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.6693
G0 X27.1742 Y12.9528
G0 Z0.5906
G1 X27.1742 Y12.9528 Z0.2756 F35.0000
G1 X27.0935 Y12.9528 Z0.2756 F145.0000
G1 X27.0935 Y3.1522 Z0.2756 F145.0000
G2 X26.3798 Y1.6553 Z0.2756 I-1.9254 J-0.0006 F145.0000
G2 X24.1811 Y0.8671 Z0.2756 I-2.1977 J2.6698 F145.0000
G1 X19.2835 Y0.8671 Z0.2756 F145.0000
G1 X19.2835 Y0.7864 Z0.2756 F145.0000
G1 X24.1802 Y0.7864 Z0.2756 F145.0000
G3 X26.5108 Y1.6605 Z0.2756 I0.0019 J3.5391 F145.0000
G3 X27.1742 Y3.1534 Z0.2756 I-1.3455 J1.4918 F145.0000
G1 X27.1742 Y12.9528 Z0.2756 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 08_T2_Pocket_SideRight_TambourGroove_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

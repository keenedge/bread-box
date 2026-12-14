(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-14 15:24:18.098118)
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
G0 X28.1244 Y10.4867
G0 Z0.5906
G1 X28.1244 Y10.4867 Z0.2756 F35.0000
G1 X27.9631 Y10.4867 Z0.2756 F145.0000
G2 X28.0034 Y10.3952 Z0.2756 I-0.0828 J-0.0911 F145.0000
G1 X28.0034 Y2.9388 Z0.2756 F145.0000
G2 X27.0886 Y1.5354 Z0.2756 I-1.5333 J-0.0003 F145.0000
G2 X26.0753 Y1.3184 Z0.2756 I-1.0119 J2.2502 F145.0000
G1 X19.9532 Y1.3184 Z0.2756 F145.0000
G1 X19.9532 Y1.2377 Z0.2756 F145.0000
G1 X26.0743 Y1.2377 Z0.2756 F145.0000
G3 X27.2034 Y1.5003 Z0.2756 I0.0021 J2.5498 F145.0000
G3 X28.0842 Y2.9401 Z0.2756 I-0.7345 J1.4386 F145.0000
G1 X28.0842 Y10.3952 Z0.2756 F145.0000
G2 X28.1244 Y10.4867 Z0.2756 I0.1230 J0.0005 F145.0000
G0 Z0.6693
G0 Z0.6693
(Finish operation: 06_T2_Pocket_SideRight_TambourGroove_Finish)
(Begin postamble)
G0 Z0.6693
M05
G17 G54 G90 G80 G40
M30

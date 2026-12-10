(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: SlotBoard.FCStd)
(Output Time: 2026-12-09 12:24:57.415729)
(Begin preamble)
G17 G54 G40 G80 G90 G94 G20
G0 Z1.1344
(Begin operation: Fixture)
(Machine units: in/min)
G54
(Finish operation: Fixture)
(Begin operation: T2 1/4in flat J_SlotBoard)
(Machine units: in/min)
(T2 1/4in flat J_SlotBoard)
(Begin toolchange)
M5
T2 M6
M3 S18000
(Finish operation: T2 1/4in flat J_SlotBoard)
(Begin operation: 02_T2_Pocket_Slot_Finish)
(Machine units: in/min)
(02_T2_Pocket_Slot_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z1.1344
G0 X3.1112 Y2.7500
G0 Z1.0556
G1 X3.1112 Y2.7500 Z0.6875 F35.0000
G1 X2.8888 Y2.7500 Z0.6875 F145.0000
G1 X2.8888 Y1.0000 Z0.6875 F145.0000
G1 X3.1112 Y1.0000 Z0.6875 F145.0000
G1 X3.1112 Y2.7500 Z0.6875 F145.0000
G0 Z1.1344
G0 Z1.1344
(Finish operation: 02_T2_Pocket_Slot_Finish)
(Begin postamble)
G0 Z1.1344
M05
G17 G54 G90 G80 G40
M30

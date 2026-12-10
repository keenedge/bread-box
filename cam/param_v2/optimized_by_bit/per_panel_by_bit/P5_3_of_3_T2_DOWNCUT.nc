(P5 J7_SlatMat - STAGE 3 OF 3: T2 1/4in DOWNCUT. Load 1/4in DOWNCUT, zero Z on the SPOILBOARD, run.)
(===== J7_SlatMat-03_T2_Profile_Mat_trim_Finish =====)
(Exported by FreeCAD)
(Post Processor: refactored_masso_g3_post)
(Cam File: BreadBox_CAM_12mm.FCStd)
(Output Time: 2026-12-10 12:51:44.231778)
(Begin preamble)
G17 G54 G40 G80 G90 G94 G20
G0 Z0.5118
(Begin operation: Fixture)
(Machine units: in/min)
G54
(Finish operation: Fixture)
(Begin operation: T2 1/4in DOWNCUT J7_SlatMat)
(Machine units: in/min)
(T2 1/4in DOWNCUT J7_SlatMat)
(Begin toolchange)
M5
T2 M6
M3 S18000
(Finish operation: T2 1/4in DOWNCUT J7_SlatMat)
(Begin operation: 03_T2_Profile_Mat_trim_Finish)
(Machine units: in/min)
(03_T2_Profile_Mat_trim_Finish)
(Compensated Tool Path. Diameter: 6.35)
G0 Z0.5118
G0 X15.4624 Y9.5372
G0 Z0.4331
G1 X15.4624 Y9.5372 Z0.0472 F35.0000
G2 X15.4990 Y9.4488 Z0.0472 I-0.0884 J-0.0884 F145.0000
G1 X15.4990 Y0.4724 Z0.0472 F145.0000
G2 X15.3740 Y0.3474 Z0.0472 I-0.1250 J0.0000 F145.0000
G1 X0.4724 Y0.3474 Z0.0472 F145.0000
G2 X0.3474 Y0.4724 Z0.0472 I0.0000 J0.1250 F145.0000
G1 X0.3474 Y9.4488 Z0.0472 F145.0000
G2 X0.4724 Y9.5738 Z0.0472 I0.1250 J-0.0000 F145.0000
G1 X15.3740 Y9.5738 Z0.0472 F145.0000
G2 X15.4624 Y9.5372 Z0.0472 I-0.0000 J-0.1250 F145.0000
G0 Z0.5118
G0 Z0.5118
(Finish operation: 03_T2_Profile_Mat_trim_Finish)
(Begin postamble)
G0 Z0.5118
M05
G17 G54 G90 G80 G40
M30

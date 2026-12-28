(J12_DrawerSideFlip - runner groove on the OUTSIDE face of each drawer side)
(Run once per side. Side outside face up, bottom edge on the Y0 fence, one end on the X0 stop.)
(Z0 = spoilboard top. Groove 7.2 wide x 5.0 deep, Y 18.4..25.6 mm from the bottom edge.)
(T2 1/4in flat, 18000 rpm, 145 in/min, plunge 35 in/min.)
G17 G54 G40 G80 G90 G94 G20
G0 Z0.6693
M5
T2 M6
M3 S18000
(roughing)
G0 X-0.3150 Y0.8612
G0 Z0.5118
G1 Z0.3740 F35.0
G1 X9.4409 F145.0
G1 Y0.8711
G1 X-0.3150
G0 Z0.6693
G0 X-0.3150 Y0.8612
G0 Z0.5118
G1 Z0.2756 F35.0
G1 X9.4409 F145.0
G1 Y0.8711
G1 X-0.3150
G0 Z0.6693
(finish walls, full depth)
G0 X-0.3150 Y0.8494
G0 Z0.5118
G1 Z0.2756 F35.0
G1 X9.4409 F145.0
G0 Z0.6693
G0 X9.4409 Y0.8829
G0 Z0.5118
G1 Z0.2756 F35.0
G1 X-0.3150 F145.0
G0 Z0.6693
G0 X0 Y0
M5
G17 G54 G90 G80 G40
M30

# Bread box cut list - 12 mm laminated ash

Finished sizes are from BreadBox_param_v2 at 12 mm: 381.5 x 249.2 x 332.5 outside (fit-glued-panels, 2026-12-10, sized to Max's glued panels). Grain runs along the length of
every part; on the CNC blanks it runs along the blank's long side (X). Panels are edge-glued, at most
48" long and at most 14.5" wide. P1a-P3 are ALREADY glued and planed (Max's measured sizes below); each one goes on the CNC as it is,
untrimmed, with the parts centred on it (3/8" between parts, at least 3/8" to the long edges and 1" to the ends).
The slats come from board D planed to 7 mm, by ONE of two CNC methods: P4 (loose strips, J7_SlatStrips, run 5 times)
or P5 (a glued-up mat with canvas under it, J7_SlatMat). Board feet below count P4.

## Parts

| Part | Qty | L x W x T (mm) | L x W x T (in) | Grain | Panel |
|---|---|---|---|---|---|
| SideLeft | 1 | 332.5 x 249.2 x 12 | 13.09 x 9.81 x 0.472 | vertical, along the 332 height | P1a |
| SideRight | 1 | 332.5 x 249.2 x 12 | 13.09 x 9.81 x 0.472 | vertical, along the 332 height | P1a |
| Back | 1 | 369.5 x 325.9 x 12 | 14.55 x 12.83 x 0.472 | left to right, along 370 (ends rabbeted to a 6.6 mm lip into the sides) | P1b |
| Top | 1 | 369.5 x 199.2 x 12 | 14.55 x 7.84 x 0.472 | left to right, along 370 | P1b |
| Shelf | 1 | 369.5 x 243.2 x 12 | 14.55 x 9.57 x 0.472 | left to right, along 370 | P1c |
| DrawerFront | 1 | 353.5 x 88 x 12 | 13.92 x 3.46 x 0.472 | left to right, along 354 | P2a |
| DrawerBack | 1 | 335.5 x 88 x 12 | 13.21 x 3.46 x 0.472 | left to right, along 336 | P2a |
| DrawerSideL | 1 | 223.2 x 88 x 12 | 8.79 x 3.46 x 0.472 | front to back, along 223 | P2a |
| DrawerSideR | 1 | 223.2 x 88 x 12 | 8.79 x 3.46 x 0.472 | front to back, along 223 | P2a |
| SlicingBoard | 1 | 328.5 x 204.2 x 12 | 12.93 x 8.04 x 0.472 | front to back, along the slots (204) | P2b |
| DrawerBottom | 1 | 335.5 x 211.2 x 6.35 | 13.21 x 8.31 x 0.250 | side to side, along 336 | P3 |
| Slat | 19 | 365.5 x 12 x 7 | 14.39 x 0.47 x 0.276 | along the slat (366) | P4 or P5 |

Not wood: crumb tray (sheet metal), drawer pull and tambour handle (round bar, 10 and 8 mm),
tambour canvas (about 1 mm cotton duck or linen: 336 x 228 mm for method B, glued to the back of the slats
15 mm in from each end; for method A, the whole 390 x 252 mat, cut back 15 mm from each slat end after).

## Thickness

- 6.35 mm parts: glue up at 12 mm and plane to 6.35 (1/4"), or resaw
- 7 mm parts: board D planed to 7 mm; the CNC cuts the 12 mm slat width (J7_SlatStrips or J7_SlatMat)
- 12 mm parts: 12 mm panel as is

## Panels

| Panel | For | Rough L x W (in) | Rough L x W (mm) | Finished (mm) | Yields |
|---|---|---|---|---|---|
| P1a | Box sides panel (J12_BoxSides) | 31.50 x 11.50 | 800 x 292 | 800 x 292 x 12 | SideLeft, SideRight |
| P1b | Box back and top panel (J12_BoxBackTop) | 31.50 x 14.50 | 800 x 368 | 800 x 368 x 12 | Back, Top |
| P1c | Shelf panel (J12_Shelf) | 18.50 x 10.50 | 470 x 267 | 470 x 267 x 12 | Shelf |
| P2a | Drawer panel (J12_Drawer) | 27.00 x 11.50 | 686 x 292 | 686 x 292 x 12 | DrawerFront, DrawerBack, DrawerSideL, DrawerSideR |
| P2b | Slicing board panel (J12_SlicingBoard) | 12.00 x 14.50 | 305 x 368 | 305 x 368 x 12 | SlicingBoard (grain along X, along the slots) |
| P3 | Drawer bottom panel (J6_DrawerBottom) | 18.00 x 11.00 | 457 x 279 | 457 x 279 x 6.35 | DrawerBottom |
| P4 | Slat strip blanks, method B (J7_SlatStrips, run 5 times) | 16.08 x 4.09 | 409 x 104 | 390 x 104 x 7 | 5 pieces of board D, each 4 strips 366 x 12 x 7 -> 20 strips (19 + 1 spare) |
| P5 | Slat mat blank, method A (J7_SlatMat), canvas glued under it | 19.33 x 10.42 | 491 x 265 | 390 x 252 x 7 | 19 slats 366 x 12 x 7 on canvas, V-grooved apart (3 strips of board D glued up) |

## Board feet

| | bf |
|---|---|
| Finished parts, net (bounding blocks at model thickness) | 3.57 |
| Panels glued at 12 mm (14.06 sq ft of panel) | 6.64 |
| **Buy: 4/4 rough, planed to 12 mm, +20%** | **16.9** |
| Buy: 5/4 rough resawn into two 12 mm boards, +20% | 10.5 |
| Buy: surfaced 1/2" billed on actual thickness, +20% | 8.0 |

Assumptions: 1 bf = 144 cubic inches at nominal thickness; 4/4 rough is billed as 1" thick and planed
down to 12 mm; 20% extra for defects, jointing glue lines and planer snipe. P3 (the drawer bottom) is
counted as a 12 mm glue-up planed to 6.35, the slat blanks as 12 mm planed to 7.
5/4 rough (about 32 mm) resaws into two 12 mm boards;
4/4 cannot. Surfaced 1/2" stock planes to 12 mm.

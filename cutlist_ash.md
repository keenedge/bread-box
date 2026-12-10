# Bread box cut list - 12 mm laminated ash

Finished sizes are from BreadBox_param_v2 at 12 mm: 455.6 x 335.2 x 326.4 outside (lid-under-top, 2026-12-10). Grain runs along the length of
every part; on the CNC blanks it runs along the blank's long side (X). Panels are edge-glued, at most
48" long and at most 14.5" wide (one pass on a 15" planer), with 2" spare at each end and 1/4" trim on each long edge. P1a-P3 finish to the CNC blank sizes in cam\README_CAM.txt.
The slats come from board D planed to 7 mm, by ONE of two CNC methods: P4 (loose strips, J7_SlatStrips, run 6 times)
or P5 (a glued-up mat with canvas under it, J7_SlatMat). Board feet below count P4.

## Parts

| Part | Qty | L x W x T (mm) | L x W x T (in) | Grain | Panel |
|---|---|---|---|---|---|
| SideLeft | 1 | 326.4 x 335.2 x 12 | 12.85 x 13.20 x 0.472 | vertical, along the 326 height | P1a |
| SideRight | 1 | 326.4 x 335.2 x 12 | 12.85 x 13.20 x 0.472 | vertical, along the 326 height | P1a |
| Back | 1 | 431.6 x 319.8 x 12 | 16.99 x 12.59 x 0.472 | left to right, along 432 (turned to keep P1b under 14.5 in) | P1b |
| Top | 1 | 443.6 x 235.2 x 12 | 17.46 x 9.26 x 0.472 | left to right, along 444 | P1b |
| Shelf | 1 | 443.6 x 329.2 x 12 | 17.46 x 12.96 x 0.472 | left to right, along 444 | P1c |
| DrawerFront | 1 | 427.6 x 88 x 12 | 16.83 x 3.46 x 0.472 | left to right, along 428 | P2a |
| DrawerBack | 1 | 409.6 x 88 x 12 | 16.13 x 3.46 x 0.472 | left to right, along 410 | P2a |
| DrawerSideL | 1 | 309.2 x 88 x 12 | 12.17 x 3.46 x 0.472 | front to back, along 309 | P2a |
| DrawerSideR | 1 | 309.2 x 88 x 12 | 12.17 x 3.46 x 0.472 | front to back, along 309 | P2a |
| SlicingBoard | 1 | 402.6 x 290.2 x 12 | 15.85 x 11.43 x 0.472 | left to right, across the slots (turned to stay under 14.5 in) | P2b |
| DrawerBottom | 1 | 409.6 x 297.2 x 6.35 | 16.13 x 11.70 x 0.250 | side to side, along 410 | P3 |
| Slat | 22 | 439.6 x 12 x 7 | 17.31 x 0.47 x 0.276 | along the slat (440) | P4 or P5 |

Not wood: crumb tray (sheet metal), drawer pull and tambour handle (round bar, 10 and 8 mm),
tambour canvas (about 1 mm cotton duck or linen: 410 x 264 mm for method B, glued to the back of the slats
15 mm in from each end; for method A, the whole 464 x 288 mat, cut back 15 mm from each slat end after).

## Thickness

- 6.35 mm parts: glue up at 12 mm and plane to 6.35 (1/4"), or resaw
- 7 mm parts: board D planed to 7 mm; the CNC cuts the 12 mm slat width (J7_SlatStrips or J7_SlatMat)
- 12 mm parts: 12 mm panel as is

## Panels

| Panel | For | Rough L x W (in) | Rough L x W (mm) | Finished (mm) | Yields |
|---|---|---|---|---|---|
| P1a | Box sides blank (J12_BoxSides) | 32.59 x 14.48 | 828 x 368 | 726 x 355 x 12 | SideLeft, SideRight |
| P1b | Box back and top blank (J12_BoxBackTop) | 41.35 x 14.04 | 1050 x 356 | 949 x 344 x 12 | Back, Top |
| P1c | Shelf blank (J12_Shelf) | 22.41 x 14.41 | 569 x 366 | 468 x 353 x 12 | Shelf |
| P2a | Drawer blank (J12_Drawer) | 35.90 x 10.32 | 912 x 262 | 810 x 249 x 12 | DrawerFront, DrawerBack, DrawerSideL, DrawerSideR |
| P2b | Slicing board blank (J12_SlicingBoard) | 20.80 x 12.87 | 528 x 327 | 427 x 314 x 12 | SlicingBoard (grain along X, across the slots) |
| P3 | Drawer bottom blank (J6_DrawerBottom) | 21.07 x 13.15 | 535 x 334 | 434 x 321 x 6.35 | DrawerBottom |
| P4 | Slat strip blanks, method B (J7_SlatStrips, run 6 times) | 19.00 x 4.09 | 483 x 104 | 464 x 104 x 7 | 6 pieces of board D, each 4 strips 440 x 12 x 7 -> 24 strips (22 + 2 spare) |
| P5 | Slat mat blank, method A (J7_SlatMat), canvas glued under it | 22.25 x 11.84 | 565 x 301 | 464 x 288 x 7 | 22 slats 440 x 12 x 7 on canvas, V-grooved apart (3 strips of board D glued up) |

## Board feet

| | bf |
|---|---|
| Finished parts, net (bounding blocks at model thickness) | 5.01 |
| Panels glued at 12 mm (19.15 sq ft of panel) | 9.05 |
| **Buy: 4/4 rough, planed to 12 mm, +20%** | **23.0** |
| Buy: 5/4 rough resawn into two 12 mm boards, +20% | 14.4 |
| Buy: surfaced 1/2" billed on actual thickness, +20% | 10.9 |

Assumptions: 1 bf = 144 cubic inches at nominal thickness; 4/4 rough is billed as 1" thick and planed
down to 12 mm; 20% extra for defects, jointing glue lines and planer snipe. P3 (the drawer bottom) is
counted as a 12 mm glue-up planed to 6.35, the slat blanks as 12 mm planed to 7.
5/4 rough (about 32 mm) resaws into two 12 mm boards;
4/4 cannot. Surfaced 1/2" stock planes to 12 mm.

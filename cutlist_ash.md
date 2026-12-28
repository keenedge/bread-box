# Bread box cut list - 12 mm laminated ash

Finished sizes are from BreadBox_param_v2 at 12 mm: 354 x 257.8 x 205.6 outside, drawer 0.75 in deep under the board (2026-12-27). Grain runs along the length of
every part; on the CNC blanks it runs along the blank's long side (X). Panels are edge-glued, at most
48" long and at most 14.5" wide (one pass on a 15" planer), with 2" spare at each end and 1/4" trim on each long edge. P1a-P3 finish to the CNC blank sizes in cam\README_CAM.txt.
The slats come from board D planed to 7 mm, by ONE of two CNC methods: P4 (loose strips, J7_SlatStrips, run 5 times)
or P5 (a glued-up mat with canvas under it, J7_SlatMat). Board feet below count P4.

## Parts

| Part | Qty | L x W x T (mm) | L x W x T (in) | Grain | Panel |
|---|---|---|---|---|---|
| SideLeft | 1 | 205.6 x 257.8 x 12 | 8.09 x 10.15 x 0.472 | vertical, along the 205.6 height | P1a |
| SideRight | 1 | 205.6 x 257.8 x 12 | 8.09 x 10.15 x 0.472 | vertical, along the 205.6 height | P1a |
| Back | 1 | 199 x 330 x 12 | 7.83 x 12.99 x 0.472 | vertical, parallel to the sides (not the long side) | P1b |
| Top | 1 | 342 x 157.8 x 12 | 13.46 x 6.21 x 0.472 | left to right, along 342 | P1b |
| Shelf | 1 | 342 x 251.8 x 12 | 13.46 x 9.91 x 0.472 | left to right, along 342 | P1c |
| DrawerFront | 1 | 326 x 43.4 x 12 | 12.83 x 1.71 x 0.472 | left to right, along 326 | P2a |
| DrawerBack | 1 | 308 x 43.4 x 12 | 12.13 x 1.71 x 0.472 | left to right, along 308 | P2a |
| DrawerSideL | 1 | 231.8 x 43.4 x 12 | 9.13 x 1.71 x 0.472 | front to back, along 231.8 | P2a |
| DrawerSideR | 1 | 231.8 x 43.4 x 12 | 9.13 x 1.71 x 0.472 | front to back, along 231.8 | P2a |
| SlicingBoard | 1 | 212.8 x 301 x 12 | 8.38 x 11.85 x 0.472 | along the slots (212.8, not the long side) | P2b |
| DrawerBottom | 1 | 308 x 219.8 x 6.35 | 12.13 x 8.65 x 0.250 | side to side, along 308 | P3 |
| Slat | 15 | 338 x 12 x 7 | 13.31 x 0.47 x 0.276 | along the slat (338) | P4 or P5 |
| DrawerRunner | 2 | 230.8 x 11.5 x 6.6 | 9.09 x 0.45 x 0.260 | along the runner; glued into the seats in the box sides | board D offcut |

Not wood: crumb tray (sheet metal), drawer pull and tambour handle (round bar, 10 and 8 mm),
tambour canvas (about 1 mm cotton duck or linen: 308 x 180 mm for method B, glued to the back of the slats
15 mm in from each end; for method A, the whole 362 x 204 mat, cut back 15 mm from each slat end after).

## Thickness

- 6.35 mm parts: glue up at 12 mm and plane to 6.35 (1/4"), or resaw
- 6.6 mm parts: rip from a board D offcut to 6.6 mm (a snug fit in the 6.6 mm seats; the drawer side grooves are 7.2)
- 7 mm parts: board D planed to 7 mm; the CNC cuts the 12 mm slat width (J7_SlatStrips or J7_SlatMat)
- 12 mm parts: 12 mm panel as is

## Panels

| Panel | For | Rough L x W (in) | Rough L x W (mm) | Finished (mm) | Yields |
|---|---|---|---|---|---|
| P1a | Box sides blank (J12_BoxSides) | 23.08 x 11.59 | 586 x 294 | 485 x 282 x 12 | SideLeft, SideRight |
| P1b | Box back and top blank (J12_BoxBackTop) | 28.19 x 14.44 | 716 x 367 | 614 x 354 x 12 | Back, Top |
| P1c | Shelf blank (J12_Shelf) | 18.41 x 11.36 | 468 x 288 | 366 x 276 x 12 | Shelf |
| P2a | Drawer blank (J12_Drawer) | 28.85 x 6.81 | 733 x 173 | 631 x 160 x 12 | DrawerFront, DrawerBack, DrawerSideL, DrawerSideR |
| P2b | Slicing board blank (J12_SlicingBoard) | 13.32 x 13.30 | 338 x 338 | 237 x 325 x 12 | SlicingBoard (grain along X, the short side) |
| P3 | Drawer bottom blank (J6_DrawerBottom) | 17.07 x 10.10 | 434 x 256 | 332 x 244 x 6.35 | DrawerBottom |
| P4 | Slat strip blanks, method B (J7_SlatStrips, run 5 times) | 15.00 x 4.09 | 381 x 104 | 362 x 104 x 7 | 5 pieces of board D, each 4 strips 338 x 12 x 7 -> 20 strips (15 + 5 spare) |
| P5 | Slat mat blank, method A (J7_SlatMat), canvas glued under it | 18.25 x 8.53 | 464 x 217 | 362 x 204 x 7 | 15 slats 338 x 12 x 7 on canvas, V-grooved apart (3 strips of board D glued up) |

## Board feet

| | bf |
|---|---|
| Finished parts, net (bounding blocks at model thickness) | 2.53 |
| Panels glued at 12 mm (12.06 sq ft of panel) | 5.70 |
| **Buy: 4/4 rough, planed to 12 mm, +20%** | **14.5** |
| Buy: 5/4 rough resawn into two 12 mm boards, +20% | 9.0 |
| Buy: surfaced 1/2" billed on actual thickness, +20% | 6.8 |

Assumptions: 1 bf = 144 cubic inches at nominal thickness; 4/4 rough is billed as 1" thick and planed
down to 12 mm; 20% extra for defects, jointing glue lines and planer snipe. P3 (the drawer bottom) is
counted as a 12 mm glue-up planed to 6.35, the slat blanks as 12 mm planed to 7.
5/4 rough (about 32 mm) resaws into two 12 mm boards;
4/4 cannot. Surfaced 1/2" stock planes to 12 mm.

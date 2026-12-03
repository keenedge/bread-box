# Bread box cut list - 12 mm laminated ash

Finished sizes are from BreadBox_param_v2 at 12 mm, 330 x 180 x 180 chamber (2026-12-03). Grain runs along the length of
every part; on the CNC blanks it runs along the blank's long side (X). Panels are edge-glued, at most
48" long and at most 14.5" wide (one pass on a 15" planer), with 2" spare at each end and 1/4" trim on each long edge. P1a-P3 finish to the CNC blank sizes in cam\README_CAM.txt.

## Parts

| Part | Qty | L x W x T (mm) | L x W x T (in) | Grain | Panel |
|---|---|---|---|---|---|
| SideLeft | 1 | 294 x 200 x 12 | 11.57 x 7.87 x 0.472 | vertical, along the 294 height | P1a |
| SideRight | 1 | 294 x 200 x 12 | 11.57 x 7.87 x 0.472 | vertical, along the 294 height | P1a |
| Back | 1 | 287.4 x 330 x 12 | 11.31 x 12.99 x 0.472 | vertical, parallel to the sides (not the long side) | P1b |
| Shelf | 1 | 342 x 194 x 12 | 13.46 x 7.64 x 0.472 | left to right, along 342 | P1b |
| Top | 1 | 342 x 100 x 12 | 13.46 x 3.94 x 0.472 | left to right, along 342 | P1b |
| DrawerFront | 1 | 326 x 88 x 12 | 12.83 x 3.46 x 0.472 | left to right, along 326 | P2a |
| DrawerBack | 1 | 308 x 88 x 12 | 12.13 x 3.46 x 0.472 | left to right, along 308 | P2a |
| DrawerSideL | 1 | 174 x 88 x 12 | 6.85 x 3.46 x 0.472 | front to back, along 174 | P2a |
| DrawerSideR | 1 | 174 x 88 x 12 | 6.85 x 3.46 x 0.472 | front to back, along 174 | P2a |
| SlicingBoard | 1 | 155 x 301 x 12 | 6.10 x 11.85 x 0.472 | along the slots (155, not the long side) | P2b |
| DrawerBottom | 1 | 308 x 162 x 6.35 | 12.13 x 6.38 x 0.250 | side to side, along 308 | P3 |
| Slat | 18 | 338 x 12 x 8 | 13.31 x 0.47 x 0.315 | along the slat (338) | P4 |
| Tongue | 36 | 20 x 8 x 6 | 0.79 x 0.31 x 0.236 | along the slat (20) | P4 |

Not wood: crumb tray (sheet metal), drawer pull and tambour handle (round bar, 10 and 8 mm).

## Thickness

- 6 mm parts: rip 6 mm strips from the 12 mm panel, plane the 12 mm face to 8, crosscut at 20
- 6.35 mm parts: glue up at 12 mm and plane to 6.35 (1/4"), or resaw
- 8 mm parts: rip 9 mm strips from the 12 mm panel, plane to 8; the 12 mm panel thickness is the slat width
- 12 mm parts: 12 mm panel as is

## Panels

| Panel | For | Rough L x W (in) | Rough L x W (mm) | Finished (mm) | Yields |
|---|---|---|---|---|---|
| P1a | Box sides blank (J12_BoxSides) | 30.04 x 9.32 | 763 x 237 | 661 x 224 x 12 | SideLeft, SideRight |
| P1b | Box back, shelf and top blank (J12_BoxBackTop) | 31.67 x 14.36 | 804 x 365 | 703 x 352 x 12 | Back, Shelf, Top |
| P2a | Drawer blank (J12_Drawer) | 26.57 x 10.32 | 675 x 262 | 573 x 249 x 12 | DrawerFront, DrawerBack, DrawerSideL, DrawerSideR |
| P2b | Slicing board blank (J12_SlicingBoard) | 11.05 x 13.30 | 281 x 338 | 179 x 325 x 12 | SlicingBoard (grain along X, the short side) |
| P3 | Drawer bottom blank (J6_DrawerBottom) | 17.07 x 7.82 | 434 x 199 | 332 x 186 x 6.35 | DrawerBottom |
| P4 | Slats and tongue strips (table saw) | 17.31 x 11.05 | 440 x 281 | 338 x 268 x 12 | 20 strips 338 x 9 -> slats 338 x 12 x 8 (18 + 2 spare); 3 strips 338 x 6 -> 42 tongues 20 x 8 x 6 |

## Board feet

| | bf |
|---|---|
| Finished parts, net (bounding blocks at model thickness) | 2.66 |
| Panels glued at 12 mm (10.28 sq ft of panel) | 4.86 |
| **Buy: 4/4 rough, planed to 12 mm, +20%** | **12.3** |
| Buy: 5/4 rough resawn into two 12 mm boards, +20% | 7.7 |
| Buy: surfaced 1/2" billed on actual thickness, +20% | 5.8 |

Assumptions: 1 bf = 144 cubic inches at nominal thickness; 4/4 rough is billed as 1" thick and planed
down to 12 mm; 20% extra for defects, jointing glue lines and planer snipe. P3 (the drawer bottom) is
counted as a 12 mm glue-up planed to 6.35. 5/4 rough (about 32 mm) resaws into two 12 mm boards;
4/4 cannot. Surfaced 1/2" stock planes to 12 mm.

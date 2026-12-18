# 3/4in chamfered slats: FreeCAD model + CAM

`SlatPanel_3-4in_Chamfer.FCStd` (FreeCAD 1.1) holds the finished panel, the six gap centrelines and a CAM Job.

- Blank 5 7/8 x 19in x 7mm. X along the 19in, X0 Y0 = blank lower-left, **Z0 = spoilboard**.
- Five 19.05mm (3/4in) slats on a 1in pitch, six gap cuts at Y 11.11 / 36.51 / 61.91 / 87.31 / 112.71 / 138.11 mm.
- Tool centre runs X 38.1 to 444.5mm (16in, centred on the 19in), so the slats stay joined by ~35mm at each end (crosscut later).

| File | Tool | Op |
|---|---|---|
| `1_of_2_T6_VBIT_freecad.nc` | T6 3/8in 90deg V-bit | Engrave on a closed loop round each slot (`VBitLoops`), tip to Z 4.5 (2.5 deep) in 2 steps, 60 / 20 in/min |
| `2_of_2_T5_COMPRESSION_freecad.nc` | T5 1/4in compression | Engrave on the gap centrelines, through to Z -0.2 in 3 steps, 78.7 / 35 in/min |

The V-bit loop runs 2.675mm each side of the gap centreline, so its tip is 0.5mm inside the 1/4in slot edge. At 2.5mm deep
it leaves a 2 x 2mm 45deg chamfer on **both** long edges and round the slot ends (model sections at X 240 and along a gap
confirm it). A centreline V would have to be 10.35mm wide, too big for the 3/8in (9.5mm) bit, so the loop replaced it on
2026-12-18 (Max). Same toolpaths as the hand-written `../1_of_2_T6_VBIT.nc` / `../2_of_2_T5_COMPRESSION.nc`.

Posted with FreeCAD's `refactored_masso_g3` post, inch output. For the Onefinity Elite (MASSO G3), run_headless.py strips the
post's `G43 Hn` and adds a `MSG ... ZERO Z ON SPOILBOARD` prompt after each tool change, like the hand-written files.

Rebuild everything (model, job, FCStd, NC) without the GUI:

```
D:\sw\portable\FreeCAD_1.1.3-Windows-x86_64-py311\bin\freecadcmd.exe run_headless.py
```

`build_cam.py` hands each Engrave op its tool controller directly: with two controllers in a job, FreeCAD otherwise
opens a "choose tool controller" dialog (GUI) or fails (headless).

# p15 — VERBRAUCHER 230V / CONSUMER 230V (Blatt 1, =1DA0.E1 +1DL1, 30.11.92)

Custom elements (schematic/qet_elements/emco_pc_turn_50/, copied to the user element collection):
- `p15_fan_motor.elmt` — 1~ fan motor with terminals 1, 2, PE on top (index 0,1,2), housing-earth hook, label + comment texts.
- `p15_xtap.elmt` — X1 terminal sitting on a bus line (terminals w=0, e=1, tap s=2), label = pin number.
- `p15_pe_rail_down.elmt` — PE-SCHIENE as in the shared pe_rail but with its terminal at the bottom (wire leaves downwards).
- `p15_xref_left.elmt` — off-sheet cross-reference with the text to the LEFT of the tick and terminal facing east
  (the shared xref rotated 180 puts the text under the wire).

Notes / uncertain readings:
- The shared L/N/PE runs to the motors were drawn as M2→M1 conductors whose horizontal segment is moved with
  `move_conductor_segment` (segment 2) to three heights, like the original; the junction dots sit at the bends.
- Between the PE rail and the PE junction the scan shows a faint/dotted line; drawn as a normal solid conductor.
- Motor ratings "Lüfter 230VAC / 50/60Hz / 0.125A" are the element `comment` (3 lines).
- `=.C1 -X1` terminal designation is free text; pin numbers 2 (L) and 5 (N) are the tap labels.
- Cross references read: `230VAC/=.C1/1.5`, `N/=.C1/1.5`, `230VAC1/=1DB1.D1/1.3`, `N1/=1DB1.D1/1.3`.

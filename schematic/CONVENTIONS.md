# Recreating the EMCO PC Turn 50 schematic in QElectroTech — conventions

> Written for redrawing the original documentation (folders `schematic/sheets/pNN`, not published) and reused
> unchanged for the retrofit folios in `schematic/sheets_v2/`.

Project root: the repository root (all paths below are relative to it)
Original scans (2000 px wide PNG, one per PDF page): `reference/pages/pNN.png`.
Schematic sheets are pages p08–p23, one QElectroTech folio each. Parts list: p02–p05.

## Tooling

`schematic/tools/qet <tool> '<json>'` or `schematic/tools/qet <tool> - < args.json` runs one tool of QElectroTech's bundled
helper (`/Applications/qelectrotech.app/Contents/Resources/mcp/README.md` documents every tool; the
op list and argument names of `qet_edit` are in `qet_mcp.py`, dict `OPS` near line 1545).
Useful tools: `qet_element_search` (directory `/Applications/qelectrotech.app/Contents/Resources/elements`),
`qet_edit`, `qet_export` (format `png`, output a directory), `qet_layout_check`, `qet_elements`, `qet_element_info`.
Paths must stay inside the project root. Do not set QET_MCP_ALLOW_ANY_PATH or similar overrides.

For `qet_edit`, always pass `"elements_dir": "/Applications/qelectrotech.app/Contents/Resources/elements"`
and `"overwrite": true`, start from `schematic/empty.qet` (a project with 0 folios), and write to your own
`schematic/sheets/pNN/test.qet`.

## Deliverable per sheet

`schematic/sheets/pNN/ops.json`: a JSON **array** of qet_edit operations that draws exactly one folio.
- The first op is `{"op":"add_folio","id":"F"}`; every op refers to the folio as `"$F"` (never a number).
- Element ids must be unique within the sheet (prefix not needed; each sheet runs as its own qet_edit call).
- It must run cleanly (every op `succeeded: true`) against `schematic/empty.qet`, and the exported PNG must
  match the original sheet closely.
The final project is assembled by running each sheet's ops in page order against one project.

## Folio header (copy, then fill in from the sheet's title block)

```json
{"op":"add_folio","id":"F"},
{"op":"set_folio_border","folio":"$F","property":"columns","value":"8"},
{"op":"set_folio_border","folio":"$F","property":"column-width","value":"150"},
{"op":"set_folio_border","folio":"$F","property":"rows","value":"5"},
{"op":"set_folio_border","folio":"$F","property":"row-height","value":"150"},
{"op":"set_folio_border","folio":"$F","property":"display-rows","value":"false"},
{"op":"set_conductor_default","folio":"$F","property":"displaytext","value":"false"},
{"op":"set_folio","folio":"$F","property":"title","value":"EINSPEISUNG / POWER SUPPLY"},
{"op":"set_folio","folio":"$F","property":"author","value":"Schörghofer"},
{"op":"set_folio","folio":"$F","property":"plant","value":"=1DA0.C1"},
{"op":"set_folio","folio":"$F","property":"locmach","value":"+1DL1"},
{"op":"set_folio","folio":"$F","property":"folio","value":"1"},
{"op":"set_folio","folio":"$F","property":"filename","value":"A6./PC/ST/D"}
```
title = "Benennung" (German / English), author = "Bearb.", plant = the `=…` box, locmach = the `+…` box,
folio = "Blatt", filename = "Zeichnungs-Nr." (all from the bottom-right title block of the sheet).

## Coordinates

The drawing area is 1200 × 750 px (8 columns of 150). Map a point of the 2000 px scan to the folio with
`qx = (img_x - 113) * 0.668`, `qy = (img_y - 100) * 0.668`, then snap to the 10 px grid.
Column 8 (x ≈ 1050–1200) holds the legend, as in the original.

## Symbols

- Prefer standard symbols from the common collection (`common://…`, found with `qet_element_search`).
- Shared custom symbols (already installed, do NOT modify):
  - `custom://emco_pc_turn_50/xref.elmt`: off-sheet cross-reference. Wire ends here; one terminal on its
    left (index 0, faces west). Its label is the reference text, e.g. `24VDC/=.M1/1.1`. Rotate it
    (`rotate_element`, angle 90/180/270) for wires that leave up/down/left.
  - `custom://emco_pc_turn_50/pin.elmt`: connector/terminal pin as an open circle, wire passes through
    top (index 0) → bottom (index 1); label = pin number. Rotate 90 for horizontal wires.
  - `custom://emco_pc_turn_50/pe_rail.elmt`: "PE-SCHIENE protective earth terminal", terminal on top.
- If you need a symbol that the library lacks (a board with many connector pins, a tapped transformer, a
  3-pole key switch …), write your own `.elmt` as XML to `schematic/qet_elements/emco_pc_turn_50/pNN_<name>.elmt`
  (use `schematic/qet_elements/emco_pc_turn_50/xref.elmt` as a format example: give it a `dynamic_text` with
  `info_name` `label` so its label shows) and copy it to
  `~/Library/Application Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50/`;
  then refer to it as `custom://emco_pc_turn_50/pNN_<name>.elmt`. Check it with `qet_element_info`.
  Only create files with your own `pNN_` prefix.
- Boards/PCBs and device enclosures drawn as dash-dot boxes in the original: either a custom element, or
  `add_shape` rectangle + `set_shape` `line-style` `dashed`, with its designation as text.
- Give every device its label exactly as in the original (`-F1`, `-T1`, `-X20`, `=.M1 -X2` …) with `set_label`.
  Put values/ratings ("6.3AT", "15000uF", "Trafo 600VA …") as `set_info` key `comment` or as free text.
- Wires: `add_conductor` between terminals. Several wires may share one terminal (a junction dot is drawn).
  A wire is straight only if both terminals are exactly in line: use `place_element` / `align_terminal`
  or compute positions from `element_geometry`, and run `qet_layout_check` on your test.qet; fold its
  suggested moves back into the coordinates in ops.json (its uuids change on every run).
- Item markers like `<1>`, `<2>` and the legend (German list at top, English list below, column 8):
  `add_text`.

## Fidelity

Reproduce every device, label, wire, pin number and cross-reference text of the original. Electrical
connectivity matters most; layout should resemble the original. Do not invent connections; where the scan is
illegible, take the best reading and list it in `schematic/sheets/pNN/NOTES.md`.

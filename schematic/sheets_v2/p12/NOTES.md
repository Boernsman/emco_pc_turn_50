# p12 V2: SPANNUNGSVERSORGUNG 24VDC STEUERUNG / POWER SUPPLY 24VDC CONTROL UNIT (V2 Mesa 7I76EU), Blatt 1, index B

gen.py (derived from schematic/sheets/p12/gen.py) writes ops.json; run.sh regenerates ops.json, test.qet, png/.
270 ops, all succeed. qet_layout_check score 97: the only warnings are wire_through_symbol on the left-pointing
24VDC-F xref (its 140 px element box lies over its own wire, as with rotated xrefs elsewhere).

Content (per schematic/MESA_7I76EU_SIGNALMAP.md, "Power"):
- -A2, -A3, -A5 and the -A5-X1/-A2-X9/-A3-X11 ribbon removed (note at the bottom of the sheet).
- -A1 stepper board feed (X2:3 / X2:5 -> -A1-X101:1/3) unchanged from V1.
- Regulated supply =1DA0.M1 -G10 (custom v2p12_psu.elmt, e.g. Mean Well HDR-60-24): L from xref
  230VAC/=1DA0.C1/1.5 via -F10 1AT, N from xref N/=1DA0.C1/1.5, PE to a PE rail symbol, V- to GND bus tap X2:6,
  V+ = net 24VDC-F (line at y=150) -> -F1, -F3 and outgoing xref 24VDC-F/=1DA0.M1/1. Note DE/EN at the bottom.
- The A10 frame ground and -G10 PE are drawn to two PE-SCHIENE symbols (same PE rail).
- TB1 pin pitch reduced to 30 px to make room for -G10.
- 24VDC-F -> -F3 2,5AT -> -A10 TB3:21/22 UNREG LOGIC PWR+ IN; -X2:6 -> TB3:23/24 GND.
- 24VDC-F -> -F1 2,5AT -> TB1:1-4 VFIELD; TB1:5 VIN not wired (W1 left); -X2:6 (right) -> TB1:6-8 GND.
- -F2 2,5AT kept as spare (output not wired; was -A3 X225:3).
- Frame ground blade (FG) -> PE rail.
- -A10 drawn as add_shape rectangle with line-style "dashdot" (renders as DashDotLine).

Layout changes vs V1: -X2 taps moved to the -A10 pin positions (TB3 x=370..490, -F2 x=510, TB1 x=590..870),
right-hand xrefs moved from x=920 to x=940. -X2 terminal numbers kept from V1 (3/5/3/6/3/3/6).
Pin labels ("TB1:1" ...) sit just inside the board below each pin so they do not touch the bridge wires.
The bridges TB1:1-4, TB1:6-8, TB3:21/22, TB3:23/24 are drawn as junction dots + wires above the pins.

Custom elements: v2p12_psu.elmt (new, DIN-rail AC/DC supply; terminals V-, V+, L, N, PE). Reused: pin.elmt, xref.elmt, pe_rail.elmt, p12_tap.elmt, p12_dot.elmt.
No "verify" item of the signal map concerns this sheet.

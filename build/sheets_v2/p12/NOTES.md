# p12 V2: SPANNUNGSVERSORGUNG 24VDC STEUERUNG / POWER SUPPLY 24VDC CONTROL UNIT (V2 Mesa 7I76EU), Blatt 1, index B

gen.py (derived from build/sheets/p12/gen.py) writes ops.json; run.sh regenerates ops.json, test.qet, png/.
227 ops, all succeed. qet_layout_check score 100 (only "info" crossings where the feeds cross the GND bus).

Content (per build/MESA_7I76EU_SIGNALMAP.md, "Power"):
- -A2, -A3, -A5 and the -A5-X1/-A2-X9/-A3-X11 ribbon removed (note at the bottom of the sheet).
- -A1 stepper board feed (X2:3 / X2:5 -> -A1-X101:1/3) unchanged from V1.
- -X2:3 -> -F3 2,5AT -> -A10 TB3:21/22 UNREG LOGIC PWR+ IN; -X2:6 -> TB3:23/24 GND.
- -X2:3 -> -F1 2,5AT -> TB1:1-4 VFIELD; TB1:5 VIN not wired (W1 left); -X2:6 (right) -> TB1:6-8 GND.
- -F2 2,5AT kept as spare (output not wired; was -A3 X225:3).
- Frame ground blade (FG) -> PE rail.
- -A10 drawn as add_shape rectangle with line-style "dashdot" (renders as DashDotLine).

Layout changes vs V1: -X2 taps moved to the -A10 pin positions (TB3 x=370..490, -F2 x=510, TB1 x=590..870),
right-hand xrefs moved from x=920 to x=940. -X2 terminal numbers kept from V1 (3/5/3/6/3/3/6).
Pin labels ("TB1:1" ...) sit just inside the board below each pin so they do not touch the bridge wires.
The bridges TB1:1-4, TB1:6-8, TB3:21/22, TB3:23/24 are drawn as junction dots + wires above the pins.

Custom elements: none new. Reused: pin.elmt, xref.elmt, pe_rail.elmt, p12_tap.elmt, p12_dot.elmt.
No "verify" item of the signal map concerns this sheet.

# p20 V2 — X axis control, Mesa 7I76EU (=1DA0.M1 -A10) replaces axis controller -A2

Generated with `python3 gen_v2_p20_p22.py p20 p22` (also writes ../p22/ops.json); `run.sh p20|p22` = generate + qet_edit + PNG export.
Elements: pin.elmt, xref.elmt, p20_bero.elmt, p20_refswitch.elmt (V1), common resistance.elmt, new `v2p20_dot.elmt` (junction dot, copy of p18_dot).

- X201:1 SR X ← TB6:19 OUTPUT2 (sinking) + -R11 2k2 pull-up to TB2:6 +5VP; X201:2/3 ← TB2:5/4 DIR0±; X201:4/5 ← TB2:3/2 STEP0±.
- X201 GND pin number is not documented anywhere in V1 → drawn as pin "GND" to TB2:1, marked PRÜFEN / VERIFY.
- -S1 → TB6:1 INPUT0, -B1 sw (SYXS) → TB6:2 INPUT1; sensor 24VDC / GND as xrefs `24VDC/=1DA0.M1/1`, `GND/=1DA0.M1/1`.
- K1040 kept as cable name, marked "neu / new". K3070/K3060 unchanged.
- -A1 box stays dashed (as V1); 7I76EU box dash-dot.
- -R20 2k2 ½W NPN pull-up: SYXS (Bero sw, TB6:2) to +24VDC, taken via a junction on the -S1 24VDC branch (xref 24VDC/=1DA0.M1/1); note: Bero NPN per parts list (BES 516-343-E0-X).
- Rev 3: K1040 now X201 → DIN-rail IDC16 breakout =1DA0.M1 -X104 (1:1, dashed strip) → 7I76EU. New NC limit switches
  +1DU1 -S10 (X-) / -S11 (X+) (common fin_course_nc.elmt) in series 24VDC-F → TB6:13 INPUT12. All sensor supply xrefs now
  `24VDC-F/=1DA0.M1/1` (shared junction above -S1). Signal pitch reduced to 40 px. Note "X201 Pins 11-15 messen" added.

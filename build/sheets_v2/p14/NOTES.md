# p14 V2 — 7I76EU E/A-BELEGUNG / 7I76EU I/O ASSIGNMENT (=1DA0.M1 +1DL1, Blatt 3, Index B)

- Replaces "SPS - BELEGUNG". Same style as V1 p14 (free 9-pt texts + ruled shapes, outlines 2 px). `gen.py` → ops.json
  (425 ops); `run.sh` = gen + qet_edit + PNG export. Author kept as Schörghofer (modified original sheet).
- Tables: outputs OUTPUT0–15 (terminal, function DE/EN, mode, sheet, HAL), step/dir + encoder + spindle (TB2/TB3/TB4,
  RS-422 spare), inputs INPUT0–31. Notes: HAL prefixes/loadrt/source-sink masks, PRÜFEN / VERIFY V1–V5.
- HAL naming (UNCERTAIN, marked "PRÜFEN" on the sheet): board prefix assumed `hm2_7i76eu.0` (hm2_eth names the board
  from its IDROM; the 7I76E would be `hm2_7i76e.0`), field I/O via sserial remote `7i76.0.0` →
  `hm2_7i76eu.0.7i76.0.0.input-NN / input-NN-not / output-NN / spinout / spinena / spindir`; stepgens
  `hm2_7i76eu.0.stepgen.NN`, encoder `hm2_7i76eu.0.encoder.00`. Output mode: manual names SOURCE/SINK parameters;
  HAL param names `...7i76.0.0.source` / `.sink` assumed. Values: source 0xFF01 (OUTPUT0 + spares 8–15 sourcing),
  sink 0x00FE (OUTPUT1–7 sinking). Check with `halcmd show pin hm2` / `show param hm2`.
- Inputs 8–11 via level converter -A11 K1–K4 (60 % VFIELD threshold), sync Beros with pull-ups -R20/-R21 (NPN, V4).

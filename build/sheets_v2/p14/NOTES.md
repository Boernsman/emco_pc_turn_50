# p14 V2 — 7I76EU E/A-BELEGUNG / 7I76EU I/O ASSIGNMENT (=1DA0.M1 +1DL1, Blatt 3, Index B)

- Replaces "SPS - BELEGUNG". Same style as V1 p14 (free 9-pt texts + ruled shapes, outlines 2 px). `gen.py` → ops.json
  (425 ops); `run.sh` = gen + qet_edit + PNG export. Author kept as Schörghofer (modified original sheet).
- Tables: outputs OUTPUT0–15 (terminal, function DE/EN, mode, sheet, HAL), step/dir + encoder + spindle (TB2/TB3/TB4,
  RS-422 spare), inputs INPUT0–31. Notes: HAL prefixes/loadrt/source-sink masks, PRÜFEN / VERIFY V1–V5.
- HAL naming (per coordinator, checked against a 7I76EU pin dump): board prefix `hm2_7i76e.0`, field I/O
  `hm2_7i76e.0.7i76.0.0.input-NN / input-NN-not / output-NN`, output mode params `...output_source` 0xFF01 /
  `...output_sink` 0x00FE; stepgens `hm2_7i76e.0.stepgen.NN`, encoder `hm2_7i76e.0.encoder.00`.
- INPUT12/13 = X/Z end-of-travel (-S10/-S11, -S12/-S13 NC in series), HAL input-12-not / input-13-not ->
  joint.0/1 pos/neg-lim-sw-in. Spares INPUT14-31. TB3:10 ENCB+ jumpered from TB2:17 DIR2+ (count direction).
- V6: E-stop inputs INPUT4-7 come from the unregulated X2 bus - measure <= 28 V.
- Inputs 8–11 via level converter -A11 K1–K4 (60 % VFIELD threshold), sync Beros with pull-ups -R20/-R21 (NPN, V4).

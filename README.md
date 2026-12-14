# EMCO PC Turn 50 – Mesa 7I76EU / LinuxCNC retrofit

The EMCO PC Turn 50 is a small CNC lathe from the early 1990s. This repository is a retrofit design that
replaces its original control electronics with a **Mesa 7I76EU** Ethernet step/dir + I/O card running
**LinuxCNC**:

- The 7I76EU replaces the RS485 PC card, the axis controller (Y4A 012 000), the SPS 2000 PLC and the DC/DC
  converter.
- All EMCO drives stay: the stepper boards, the main drive (FRC), the turret board, the sensors and the
  hardwired E-stop chain.

It contains:

1. **Wiring drawings** – an editable [QElectroTech](https://qelectrotech.org) project with the 11 folios the
   retrofit changes or adds, in the style and numbering of the original EMCO documentation.
2. **A signal map** – every 7I76EU terminal and the machine signal it connects to.
3. **A LinuxCNC configuration** for the retrofit.
4. **A 3D-printable mounting plate and cover** for the 7I76EU (SolidCraft design, STEP and STL).

> **Safety:** this machine contains mains voltage and moving parts. The retrofit is a design that has
> **not been tested on a machine**. Every item marked **PRÜFEN / VERIFY** on the drawings and in
> `linuxcnc/emco_pc_turn50_7i76eu/README.md` must be measured before anything is connected. The E-stop chain
> stays hardwired. Use at your own risk – see the warranty disclaimer in [LICENSE](LICENSE).

## The drawings

`EMCO_PC_Turn_50_Retrofit_Mesa7I76EU.qet` (and the `.pdf` export), 11 folios, revision index B:

| # | Folio | What changes |
|---|---|---|
| 1 | Montageplatte / mounting panel | -A2/-A3 removed; 7I76EU, level converter -A11 and pull-ups added |
| 2 | Spannungsversorgung 24VDC Steuerung | 7I76EU field and logic power from the old fuses -F1/-F3 |
| 3 | Mesa 7I76EU Anschlussbelegung | new: every terminal of TB1–TB6, the jumper table |
| 4 | Kommunikation Ethernet | PC ↔ 7I76EU (192.168.1.121) instead of RS485 |
| 5 | 7I76EU E/A-Belegung | the 32 inputs and 16 outputs, with LinuxCNC HAL names |
| 6 | Not-Aus Kreis | the hardwired chain unchanged; 7I76EU only reads it |
| 7 | Hauptantrieb Steuerung | main drive on step channel 2, spindle encoder on TB3 |
| 8, 9 | Achsantrieb X / Z Steuerung | step/dir to the stepper boards, reference switches, sync Beros |
| 10 | Werkzeugwender | turret motor and decoder on 7I76EU I/O |
| 11 | Klemmenplan X2 | terminal strip with the new connections |

The folios of the original documentation that the retrofit leaves unchanged (transformer and mains supply,
24 V supply, fans, main drive power, axis power, other terminal strips) are **not** included, so cross-references
such as `=1DA0.C1/1.6` point into the original EMCO documentation (Edition 93-5).

Open the `.qet` file with QElectroTech 0.200 or newer; all custom symbols are embedded.

## Contents

| Path | What |
|---|---|
| `EMCO_PC_Turn_50_Retrofit_Mesa7I76EU.qet` / `.pdf` | the retrofit drawings |
| `build/MESA_7I76EU_SIGNALMAP.md` | the binding pin/signal map |
| `build/CONVENTIONS.md` | drawing conventions |
| `build/sheets_v2/<folio>/` | per-folio generator script, `ops.json` (QElectroTech edit operations), `NOTES.md` |
| `qet_elements/emco_pc_turn_50/` | custom QElectroTech symbols used by the folios |
| `linuxcnc/emco_pc_turn50_7i76eu/` | LinuxCNC 2.9.1+ config: INI, HAL, turret component, commissioning checklist |
| `cad/` | 7I76EU mounting plate and cover: `.sc` (SolidCraft), `.step`, `.stl`, build scripts |
| `tools/assemble.py` | rebuilds the `.qet` project from the `ops.json` files |
| `tools/qet` | wrapper around QElectroTech's bundled MCP helper (`qet_mcp.py`) |

## Rebuilding the drawings

The `.qet` project is generated, not hand-edited: each folio is a list of QElectroTech editing operations
(`ops.json`) that is replayed through QElectroTech's scripting API.

You need macOS with QElectroTech 0.200.1 or newer in `/Applications` (it brings the `mcp/qet_mcp.py` helper and
scripting support) and Python 3.9 or newer.

```sh
# install the custom symbols into the QElectroTech user collection (once)
mkdir -p ~/Library/Application\ Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50
cp qet_elements/emco_pc_turn_50/* ~/Library/Application\ Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50/

python3 tools/assemble.py          # -> EMCO_PC_Turn_50_Retrofit_Mesa7I76EU.qet
```

Once the project is edited by hand in QElectroTech, treat the `.qet` as the master – re-running the assembly
overwrites it.

## Mounting plate and cover

`cad/mesa_7i76eu_plate.stl` and `cad/mesa_7i76eu_cover.stl`:

- **Plate:** 10 standoffs on the 7I76EU hole pattern and 4 cover pillars, all for M3 heat-set inserts
  (Ø4.0 mm holes), plus 4 Ø5.5 mm cabinet mounting holes.
- **Cover:** 2.4 mm walls, an RJ45 cut-out, a wiring window over each terminal-block column and vent slots over
  the logic section.

Print the plate flat and the cover upside down; neither needs supports. The cover assumes 22 mm of headroom above
the board and wires leaving the terminal plugs upwards – check this against your board before printing.

## Reference material (not included)

The original EMCO documentation and Mesa's 7I76EU manual are copyrighted by their owners and are not part of
this repository (see [NOTICE.md](NOTICE.md)). The 7I76EU manual (V1.14) is available from
[mesanet.com](https://www.mesanet.com/pdf/parallel/7i76euman.pdf).

## License

Copyright (C) 2026 the contributors of this repository.

This project is free software: you can redistribute it and/or modify it under the terms of the
**GNU General Public License version 3** as published by the Free Software Foundation, or (at your option)
any later version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without
even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See [LICENSE](LICENSE).

See [NOTICE.md](NOTICE.md) for trademarks and third-party material.

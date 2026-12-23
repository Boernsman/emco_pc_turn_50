# EMCO PC Turn 50 – Mesa 7I76EU / LinuxCNC retrofit

The EMCO PC Turn 50 is a small CNC lathe from the early 1990s. This repository is a retrofit design that
replaces its original control electronics with a **Mesa 7I76EU** Ethernet step/dir + I/O card running
**LinuxCNC**:

- The 7I76EU replaces the RS485 PC card, the axis controller (Y4A 012 000), the SPS 2000 PLC and the DC/DC
  converter.
- All EMCO drives stay: the stepper boards, the main drive (FRC), the turret board, the sensors and the
  hardwired E-stop chain.

It contains:

1. **The complete machine schematic** – an editable [QElectroTech](https://qelectrotech.org) project of the
   whole lathe with the retrofit (20 folios), in the style and numbering of the original EMCO documentation.
2. **A signal map** – every 7I76EU terminal and the machine signal it connects to.
3. **A LinuxCNC configuration** for the retrofit, with a 1280×800 touch screen, a job status web page,
   a simulation mode and a PC setup script.
4. **A parts list and pin-by-pin cable lists** (`docs/`).
5. **A 3D-printable mounting plate and cover** for the 7I76EU (SolidCraft design, STEP and STL).
6. **Drivers and protocols for EMCO's machine keyboards** X9B000 (USB) and X9A000 (RS-485), documented for the
   first time and usable with any LinuxCNC machine: [`emco_keyboards/`](emco_keyboards/README.md).

> **Safety:** this machine contains mains voltage and moving parts. The retrofit is a design that has
> **not been tested on a machine**. Every item marked **PRÜFEN / VERIFY** on the drawings and in
> `linuxcnc/emco_pc_turn50_7i76eu/README.md` must be measured before anything is connected. The E-stop chain
> stays hardwired. Use at your own risk – see the warranty disclaimer in [LICENSE](LICENSE).

## The control panel

![bitcrush_lathe QtVCP screen: DRO, spindle, toolpath preview, tool and overrides](docs/images/bitcrush_lathe_preview.png)

The QtVCP screen `bitcrush_lathe` (1280×800 touch) during a finishing pass. The **Settings** page shows the
machine status: E-stop chain, door, limits, references, turret and drive.

![Settings page with the machine status grid](docs/images/bitcrush_lathe_settings.png)

These are renderings of the real layout and stylesheet with sample values (`build/qtvcp/render_preview.py`). The
toolpath preview and program listing are drawn by that script, because the real ones (OpenGL backplot,
QScintilla editor) need a running LinuxCNC. See the [screen's README](linuxcnc/emco_pc_turn50_7i76eu/qtvcp/screens/bitcrush_lathe/README.md).

## The drawings

`schematic/EMCO_PC_Turn_50_V2_Mesa7I76EU.qet` (and the `.pdf` export) – the complete machine, 20 folios. Folios the
retrofit changes or adds carry revision index **B**, "(V2 Mesa 7I76EU)" in the title and today's revision date;
the others are unchanged from the original documentation (Edition 93-5) and keep its dates.

| # | Folio | Retrofit |
|---|---|---|
| 1 | Montageplatte / mounting panel | **B** – -A2/-A3 removed; 7I76EU, level converter -A11, pull-ups added |
| 2 | Einspeisung Hauptantrieb / power supply main drive | unchanged |
| 3 | 24V Versorgung / 24 V supply | unchanged |
| 4 | Einspeisung / power supply (transformer, rectifier) | unchanged |
| 5 | Spannungsversorgung 24VDC Steuerung | **B** – 7I76EU field and logic power from -F1/-F3 |
| 6 | Mesa 7I76EU Anschlussbelegung | **new** – every terminal of TB1–TB6, jumper table |
| 7 | Kommunikation Ethernet | **B** – PC ↔ 7I76EU (10.10.10.10, own subnet) instead of RS485 |
| 8 | 7I76EU E/A-Belegung | **B** – 32 inputs, 16 outputs, LinuxCNC HAL names |
| 9 | Verbraucher 230V / consumers | **B** – fans unchanged; coolant pump -M3 (relay -K10 on OUTPUT8, M8/M9) and 24 V LED strip -E1 (OUTPUT10) added |
| 10 | Not-Aus Kreis / E-stop | **B** – hardwired chain unchanged, 7I76EU only reads it |
| 11 | Hauptantrieb Leistung / main drive power | unchanged |
| 12 | Hauptantrieb Steuerung / main drive control | **B** – step channel 2, spindle encoder on TB3 |
| 13 | Achsenantrieb X-Achse Leistung / X axis power | unchanged |
| 14 | Achsantrieb X-Achse Steuerung / X axis control | **B** – step/dir, reference switch, sync Bero |
| 15 | Achsenantrieb Z-Achse / Z axis power | unchanged |
| 16 | Achsantrieb Z-Achse Steuerung / Z axis control | **B** – step/dir, reference switch, sync Bero |
| 17 | Werkzeugwender / tool turret | **B** – turret motor and decoder on 7I76EU I/O |
| 18, 19 | Klemmenpläne / terminal strips PE, X1 | **B** – pump terminals X1:7/8, PE:6 |
| 20 | Klemmenplan X2 / terminal strip X2 | **B** – new connections |

Open the `.qet` file with QElectroTech 0.200 or newer; all custom symbols are embedded.

## Contents

| Path | What |
|---|---|
| `schematic/` | everything for the machine schematic: |
| `schematic/EMCO_PC_Turn_50_V2_Mesa7I76EU.qet` / `.pdf` | the complete machine schematic with the retrofit |
| `schematic/MESA_7I76EU_SIGNALMAP.md` | the binding pin/signal map |
| `schematic/CONVENTIONS.md` | drawing conventions |
| `schematic/sheets/pNN/`, `schematic/sheets_v2/<folio>/` | per-folio generator scripts, `ops.json` (QElectroTech edit operations), `NOTES.md` (uncertain readings of the original); `sheets` = unchanged folios, `sheets_v2` = retrofit folios |
| `schematic/qet_elements/emco_pc_turn_50/` | custom QElectroTech symbols used by the folios |
| `linuxcnc/emco_pc_turn50_7i76eu/` | LinuxCNC 2.9.1+ config: INI, HAL, turret component, QtVCP touch screen `bitcrush_lathe` (AXIS + pyVCP panel as fallback), job status web page (software STOP), systemd autostart, simulation (`sim.ini`), `setup.sh`, commissioning checklist |
| `build/qtvcp/` | `gen_ui.py` generates the QtVCP screen layout (`bitcrush_lathe.ui`); `render_preview.py` renders `docs/images/` |
| `docs/BOM.md` | parts the retrofit adds |
| `docs/CABLES.md` | pin-by-pin cable and breakout lists |
| `cad/` | 7I76EU mounting plate and cover: `.sc` (SolidCraft), `.step`, `.stl`, build scripts |
| `emco_keyboards/` | EMCO machine keyboards X9B000 (USB) and X9A000 (RS-485): protocols, LinuxCNC driver `emco_panel.py`, drawings, test tools |
| `schematic/tools/assemble.py` | rebuilds the `.qet` project from the `ops.json` files |
| `schematic/tools/qet` | wrapper around QElectroTech's bundled MCP helper (`qet_mcp.py`) |

## Rebuilding the drawings

The `.qet` project is generated, not hand-edited: each folio is a list of QElectroTech editing operations
(`ops.json`) that is replayed through QElectroTech's scripting API.

You need macOS with QElectroTech 0.200.1 or newer in `/Applications` (it brings the `mcp/qet_mcp.py` helper and
scripting support) and Python 3.9 or newer.

```sh
# install the custom symbols into the QElectroTech user collection (once)
mkdir -p ~/Library/Application\ Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50
cp schematic/qet_elements/emco_pc_turn_50/* ~/Library/Application\ Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50/

python3 schematic/tools/assemble.py              # -> schematic/EMCO_PC_Turn_50_V2_Mesa7I76EU.qet (complete, 20 folios)
python3 schematic/tools/assemble.py --retrofit   # only the 11 retrofit folios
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

The scans of the original EMCO documentation and Mesa's 7I76EU manual are copyrighted by their owners and are
not part of this repository (see [NOTICE.md](NOTICE.md)). The 7I76EU manual (V1.14) is available from
[mesanet.com](https://www.mesanet.com/pdf/parallel/7i76euman.pdf).

## License

Copyright (C) 2026 the contributors of this repository.

This project is free software: you can redistribute it and/or modify it under the terms of the
**GNU General Public License version 3** as published by the Free Software Foundation, or (at your option)
any later version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without
even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See [LICENSE](LICENSE).

See [NOTICE.md](NOTICE.md) for trademarks and third-party material.

# EMCO X9B000 machine keyboard: USB protocol

The machine panel of the EMCO WinNC Sinumerik 840D/810D control keyboard (EMCO X9B000, the USB successor of
the serial X9A000). Nothing about it is published; everything here was found on 2026-12-18 by probing the
device with `tools/emco_panel_probe.py` and then mapping the answers. Drawing with all key codes:
`linuxcnc/emco_pc_turn50_7i76eu/branding/emco_panel_codes.svg` (`build/branding/gen_panel_svg.py`).

The alphanumeric keypad to the right (letters, F1–F8 next to the screen) is **not** part of this device.

## USB

| | |
|---|---|
| ID | `05bd:1379`, "Rafi GmbH & Co. KG" / "EMCO Maschinentastatur", USB 1.1 full speed, bcdDevice 1.00 |
| Interface | HID, no boot protocol; report descriptor: vendor page `0xFF00`, 8-byte input, 8-byte output, no report IDs |
| Endpoints | `0x81` interrupt IN, 8 bytes, 10 ms; output reports go as SET_REPORT over the control endpoint |
| Linux | `/dev/hidrawN` (no input device). Access for `plugdev`: `/etc/udev/rules.d/60-emco-panel.rules` |

Vendor control requests are all refused; string descriptors 5–15 return uninitialised RAM (firmware bug).

## Frames

Both directions use the first 4 bytes of the 8-byte report, the rest is 0:

```
[ cmd, a, b, ck ]    ck = (cmd + a + b) mod 253
```

The modulus 253 keeps `FD`–`FF` out of the data (presumably framing bytes of the serial X9A000).

## PC → panel

| Command | Effect |
|---|---|
| `00 00 00 00` | stop: the panel goes quiet (no heartbeat, no key reports) |
| `01 00 00 01` | start: answers `65 02 0A 71` (firmware 2.10?), then the current switch positions (`64 … 41`, `64 … 81`), then a heartbeat every second and all key/switch changes |
| `02 <code> <state> ck` | key LED: `02 <code> 11` on, `02 <code> 10` off (checked with a camera). Accepted for the codes `80`–`BB` with state `10`–`14` and `18`, otherwise error `67 02`; bit 0 of the state switches the LED, `12`/`14`/`18` = off, `13` = on, no blink mode. Every machine key (`80`–`BB`) has an LED, the softkey row (`3x`, `7x`) has none |
| `03 00 00 03` | answers `68 00 00 68` (meaning unknown); `03 01 …` is accepted silently |
| anything else | error report |

The panel keeps its started/stopped state over a USB reset; only power or `00` stops it. One test
(`03 03 10`) made it re-enumerate once; avoid sending unknown commands to a running machine.

## Panel → PC

| Report | Meaning |
|---|---|
| `64 <code> 11 ck` | key pressed |
| `64 <code> 10 ck` | key released |
| `64 <pos> 41 ck` | mode selector moved to position `00`–`0B` (12 positions, `00` = left stop): REF, JOG, EDIT, AUTO, MDA, TEACH IN, INC 1, 10, 100, 1000, 10000, handwheel (checked against the LinuxCNC screen) |
| `64 <pos> 81 ck` | feed override moved to position `00`–`16` (23 positions, `00` = left stop: 0, 1, 2, 4, 6, 8, 10, 20, 30, 40, 50, 60, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120 %) |
| `65 02 0A 71` | answer to start (version?) |
| `66 00 00 66` | heartbeat, about every second while started |
| `67 01 00 68` | error: checksum wrong |
| `67 02 00 69` | error: bad parameter |
| `67 03 00 6A` | error: unknown command |
| `68 00 00 68` | answer to `03 00` |

## Key codes

Top row (softkeys under the screen), left to right:

| M | ▲ (recall) | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 | > (etc.) | ☰ (menu select) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3A | 39 | 7F | 7E | 78 | 7D | 79 | 7A | 7B | 7C | 38 | 3C |

Machine keys, by block (rows top to bottom, then the coloured pair under the block):

| Block 1 | | Block 2 | | | Block 3 | | | Block 4 | | |
|---|---|---|---|---|---|---|---|---|---|---|
| SKIP 80 | DRY RUN 81 | – 83 | +X 84 | +C 85 | – 86 | – 87 | – A8 | chuck open A9 | chuck close AA | chip conveyor AB |
| 1x 88 | OPT STOP 89 | −Z 8B | rapid 8C | +Z 8D | spindle − 8E | spindle 100 % 8F | spindle + AC | – AD | turret AE | – AF |
| RESET 90 | SBL 91 | −C 93 | −X 94 | – 95 | | | | tailstock back B1 | tailstock fwd B2 | door B3 |
| – 98 | – 99 | – 9B | reference point 9C | – 9D | – 9E | – 9F | – B4 | coolant B5 | – B6 | – B7 |
| CYCLE STOP A0 | CYCLE START A1 | FEED STOP A3 | FEED START A5 | | SPINDLE STOP A6 | SPINDLE START B8 | | AUX OFF B9 | AUX ON BB | |

"–" = blank key. The block-4 functions are read from the pictograms and may be named differently by EMCO.
The codes follow the matrix: row offset `08`, block 4 continues at `A8`; unused codes in the range
(`82`, `8A`, `92`, `96`, `97`, …) accept LED commands but have no key.

The mapping assumes the keys were pressed row by row across all four blocks, which is the only order that
fits the counts (11, 11, 8, 11, 8 keys per row). Spot-check a few keys before relying on it.

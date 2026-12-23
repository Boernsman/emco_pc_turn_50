# EMCO X9B000 machine keyboard: USB protocol

The machine panel of the EMCO WinNC Sinumerik 840D/810D control keyboard (EMCO X9B000, the USB successor of
the serial X9A000). Nothing about it is published; everything here was found on 2026-12-18 by probing the
device with `emco_keyboards/tools/emco_panel_probe.py` and then mapping the answers. Drawing with all key codes:
`drawings/emco_x9b000_codes.svg` (`drawings/gen_x9b000_svg.py`); the serial X9A000: `drawings/emco_x9a000.svg`.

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

# EMCO X9A000: the serial predecessor (works on RS-485)

The X9A000 is the RS-232 / RS-485 version of the same machine keyboard. Its telegram protocol is known from
EMCO's PC software (below). **On RS-485 it works** (2026-12-23, section "RS-485 bus as observed"; driver:
`emco_panel.py` with `[EMCO_PANEL]PANEL = rs485`); RS-232 has not answered yet. The tests below record what
was tried before, so nobody has to repeat it. Earlier attempts by others
(groups.io Emco-CNC-Users, LinuxCNC forum "Emco control panel X9A000 retrofit", 2019–2022) stalled at the
same point: the panel only talks after WinNC's start sequence, which was never published. The one setting
reported from a WinNC capture there is **9600 baud, 7 data bits, even parity**.

Hardware (from those threads): 80C196 controller, LT1080 (RS-232) and LTC485 (RS-485) line drivers, keys as
a diode matrix on 26-pin ribbon cables (upper PCB 9 × 11), override and mode knobs are potentiometers.

| Tested | Result |
|---|---|
| Power | supplied, LED on |
| RS-232 (FTDI FT232R and Prolific PL2303 adapters, both verified by loopback), crossed and with handshake (DTR/RTS on) | silent. **No transmit voltage on pin 3** with the panel on: the LT1080 was in shutdown (see "Board") |
| RS-485 (CH340 adapter, auto direction), both A/B polarities | silent. With one polarity every send is followed by a lone `00` byte (line artifact, also without meaningful commands); with the other polarity nothing at all |
| Listening at 110 … 115200 baud, 8N1 / 7E1 / 8E1 / 7O1, while keys are pressed and knobs turned | no byte |
| Start frame of the USB panel `01 00 00 01`, raw and with `FD`/`FE`/`FF` markers, STX/ETX framing, single control characters, at all those settings | no answer |

## Protocol of the serial keyboard (from EMCO's own PC software)

Worked out from WinNC's keyboard driver (`NCKeyb.dll`, classes `CXSerialKeyboardIf`, `CXRS485KeyboardIf`,
`CXUsbKeyboardIf`) and EMCO's DOS diagnostic tool for the keyboard on a COM port (`_mtdiag.exe` with its
key table `_mttest$.dat`, "Diagnostics for EMCO control keyboard", 1994–1998). No EMCO code or data is
included here, only the behaviour needed for interoperability.

- **Line:** 9600 baud, 8 data bits, no parity, 1 stop bit (both programs).
- **WinNC setting:** `[Keyboard] ExternalKeyboard = COM1…COM4 | RS485 | USB`. WinConfig's hint: the selected
  interface type must also be activated on the keyboard. "RS485" means the keyboard as a participant on the
  machine's RS-485 bus (PC-COM card, AC88); COM is the direct RS-232 link. The manuals add: on RS-232 the
  keyboard must be switched on *after* the PC.
- **Telegram:** `[len] [20] [FA] [cmd] [data …] [ck]`; `len` counts all bytes including `ck`,
  `ck` = sum of all previous bytes mod 256. `20`/`FA` look like receiver/sender addresses. The receiver reads a
  5-byte header first, then the rest.
- **PC → keyboard:**
  - `06 20 FA 49 FA 63`: init (`'I'`)
  - `[6+4n+1] 20 FA 4B [n] [00 | 45] [n × (code, flag, type, index)] [ck]`: key table (`'K'`), at most 23
    entries per telegram, `45` (`'E'`) marks the last one. WinNC sends it right after the init.
  - `06 20 FA 44 FA 5E`: `'D'`, sent by the diagnostic tool.
- **Key table** (192 entries in EMCO's file): type `FF` index `01…39` = machine keys with the same codes as
  the USB panel (`3A` M, `39` ▲, `7F` F1 … `80` SKIP …), type `FF` index `81…E3` = the alphanumeric keypad
  (99 keys), type `FE` index `01…17` = feed override positions (23), type `FE` index `20…2B` = mode selector
  positions (12).
- **Keyboard → PC:** same frame; bytes 3–4 as a 16-bit type: `0214` key code, `0205` error, `0207` version,
  `07D1` alive.

### RS-485 bus (from WinNC's AC driver `Ncac.dll` and the old WinNC for the AC88)

- On the original PC of a PC Turn 50 the keyboard ran on RS-485: `[Keyboard] ControlKeyboard=RS485`,
  `[Installation] Machine=AC88`. The bus is driven by an ISA **PC-COM** card with its own processor and ROM; the
  AC88 axis controller, the PLC and the keyboard are participants on it. WinNC lists them as "RS485 PC BOARD",
  "AXIS CONTROLLER 88AC/96AC", "SPS OPERATING SYSTEM" and "EXTERNAL KEYBOARD" and expects keyboard version
  **≥ 1.02** (the version printed on the EPROM).
- WinNC does not drive the bus itself; it passes telegrams to the PC-COM card. The bus line settings (baud rate,
  9-bit address mode) live in the card's ROM and are not known.
- WinNC's RS-485 trace shows the telegram layout: `L` (length), `Z` (*Ziel*, destination), `Q` (*Quelle*, source),
  then either a one-character `Code` (commands such as `I`, `K`, `D`) or a 16-bit `FCode`. That is the RS-232
  telegram above, so the keyboard speaks the same protocol on both interfaces. FCodes 500–527 are named in WinNC,
  among them `0x0205` "485-Slave Error" and `0x0207` "SW-Version".
- Later WinNC versions (`BIN/extkeyb.dll`) only know the keyboard types `Keyboard232`, `Keyboard232II` and
  `KeyboardUSBII`; a manual adds that from WinNC 13 the keyboard can only be connected via RS-232.

### Board

N80C196KB16 controller, LT1080 (RS-232) and LTC485 (RS-485) next to the two 9-pin connectors (left RS-485,
right RS-232).

| Right connector (RS-232) | LT1080 | Function |
|---|---|---|
| 2 | 14 (receiver 1 in) | keyboard receives |
| 3 | 15 (transmitter 1 out) | keyboard transmits |
| 5 | 16 (GND) | ground |

So the keyboard is wired like a PC and needs a crossed (null-modem) cable: keyboard 3 → PC 2, keyboard 2 ← PC 3,
5 – 5. Where transmitter 2 (pin 8) and receiver 2 (pin 9) go is not checked yet.

Jumpers: **J200 / J201** (two 3-pin headers at the board edge between the large capacitor and the chip next to
the EPROM, marked with tiny print) and **S300 / S301** (next to the 74HCT245 key-matrix buffers). Their functions
are not documented in any EMCO manual found; moving J200, J201 or both did not switch the RS-232 transmitter on.

The LT1080 is switched by the firmware: once it was measured fully on (pin 17 VCC 5.06 V, pin 18 ON/OFF 4.95 V,
charge pump about 9 V / −8 V, both transmitter outputs about 8 V), later pin 18 stayed at 0 V (shutdown) over
several power cycles. When and why the firmware enables RS-232 is the main open question.

### Tests (2026-12-18)

| Test | Result |
|---|---|
| RS-232, WinNC start sequence (init, key table, diag) at 9600 8N1, both crossings, keyboard power-cycled after the PC port was open (`emco_keyboards/tools/emco_x9a_start.py`) | no byte, no line change |
| RS-232, init telegram every 0.2 s while the keyboard is power-cycled | no byte (LT1080 in shutdown at the time) |
| RS-485 (CH340 module, auto direction), init and diag at 16 baud rates (4800 … 250000, including 80C196 divisors of 16 MHz) in 8N1, 9th bit on the first byte, separate address byte, mark and space (`emco_keyboards/tools/emco_x9a_rs485.py`), both A/B polarities | no telegram. One polarity: a lone `00` after every send (line falls to "0" when the adapter releases it); the parity-switching variants add glitch bytes `00`/`F8`/`FE`/`FF` |

The lone `00` suggests the RS-485 line is not biased: cheap auto-direction modules drive only the "0" bits and
rely on bias resistors for "1" and idle, which the PC-COM card provided. Every RS-485 test so far may have
failed for that reason alone.

### RS-485 bus as observed (2026-12-23)

Found with the PC as bus master through a CH340 USB-RS-485 module (A/B as labelled on the module swapped; with
the other polarity only the `00` artifacts above). The 2026-12-18 tests failed because the keyboard only talks
when polled and the telegram length byte was counted differently.

- **Line:** 250 000 baud, 8 data bits + 9th bit, 1 stop bit. The keyboard is a slave at **address `20`**: the
  address byte has the 9th bit set, every other byte has it clear (on Linux mark/space parity; where that is
  missing, even/odd parity chosen per byte gives the same bits). Its answers have the 9th bit clear and follow
  about 10 µs after the last byte.
- **Frames from the PC** (`20*` = address byte with 9th bit):

  | Frame | Meaning | Answer |
  |---|---|---|
  | `20* FF` | sync | `20` |
  | `20* 02` | poll | `20` when nothing is queued, else `FA` + one telegram |
  | `20* N data… ck` | telegram to the keyboard | none (errors come with the next poll) |

  A telegram to the keyboard is the RS-232 telegram without its `20` byte: N counts the bytes from N to ck,
  ck = (`20` + N + data) mod 256. Init: `20* 05 FA 49 FA 5A`. Key table: `FA 4B n last` + n entries of 4 bytes
  (key number, `00`, code high, code low), `last` = `45` on the final telegram. A telegram that takes longer
  than about 80 ms after its address byte is refused with error `0E`; keep table telegrams short where the
  9th bit is made by switching parity.
- **Start:** init, then the complete key table. Only then are keys reported; the last table telegram is
  answered with the version telegram `07 02 | 02 01 00 00` (2.1) and the current knob positions. A diagnostic
  telegram `D` sent afterwards stops the key reports.
- **Telegrams from the keyboard:** `[len] 20 [type lo] [type hi] data [ck]`; types `0214` key/knob code (2 bytes),
  `0207` version, `0205` error (1 byte: `0E` timeout, `0F` checksum, `14` unknown command). The checksum
  includes the leading `FA` for queued telegrams (keys, knobs, version) and excludes it for error telegrams.
- **Codes:** a key reports the code from the key table on key-down; for codes `FF nn` key-up reports
  `FF nn+80`, so table indices stay below `80`. **The key numbers are the codes of the USB panel** (table
  "Key codes" above; SKIP 80, RESET 90, CYCLE START A1 …). The X9A000 has five softkeys `3B 78 3F 7A 33` plus
  `3A` (^) and `3C` (>). The knobs are entries with key number `FE` (mode selector, code `FE 20`…`FE 2B`) and
  `FD` (feed override, `FE 01`…`FE 17`; the knob never sends 02, 04, 06).
- **NC keypad** (the X9A000's second field), key numbers by position (pins `key.nc-*` in `emco_panel.py`):

  | Row | Keys (key number) |
  |---|---|
  | 1 | % 22 · / 68 · N 6E · G 67 · shift 5F |
  | 2 | 7/X 60 · 8/Y 59 · 9/Z 65 · Q 61 · ÷/@ 62 |
  | 3 | 4/I 5A · 5/J 1D · 6/K 1A · U 5E · \*/A 21 |
  | 4 | 1/F 2B · 2/D 2C · 3/L 19 · P 6F · −/R 29 |
  | 5 | ±/M 09 · 0/S 10 · ./T 0A · =/H 0C · +/LF 0E |
  | edit | // 56 · delete (crossed box) 14 · alter (box, arrow) 50 · input (yellow) 13 |
  | cursor | ← 53 · → 15 · ↑ 6C · ↓ 6B · page back 03 · page forward 05 |
  | function | 1…n 37 · blank 6A · ⊖ 25 · arrow to bar 36 · eye 41 · diamond with bar 0B |

- **Supply:** the keyboard dropped off the bus several times when its supply connector was moved; keys only
  register with a stable supply.

### Next steps

1. RS-232: still silent; RS-485 is the working interface for LinuxCNC.
2. One key (icon block, top left) did not register in the mapping run: check it.

Earlier search (before the protocol was known): `emco_keyboards/tools/emco_x9a_probe.py`, an unattended search over RS-485 (same
approach that found the USB panel's start command): per line setting likely ASCII/control commands, every single
byte, every byte pair, and every three-byte command at 9600 7E1, about 2.5 days in all. It stops and logs at the
first answer. The 9600 7E1 part (all single bytes and pairs, 1.8 % of the three-byte commands) found nothing; one
hit was line noise from unplugging. Stopped once the protocol was found in EMCO's software.

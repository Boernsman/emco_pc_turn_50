# EMCO machine keyboards X9B000 (USB) and X9A000 (RS-485) – protocols and LinuxCNC driver

EMCO machines run by the WinNC PC control (such as the PC Turn 50) came with a Sinumerik-style control keyboard: the
**X9B000** on USB and its serial predecessor **X9A000** on RS-232/RS-485. Neither protocol was ever published, and
earlier attempts to use them without WinNC stalled (groups.io Emco-CNC-Users, LinuxCNC forum "Emco control panel
X9A000 retrofit", 2019–2022). This folder documents both and contains a working **LinuxCNC driver**, so these
keyboards can keep running on a retrofitted machine, or be reused on any other LinuxCNC machine.

| Keyboard | Interface | Keys | Knobs (mode, feed override) | LEDs | Status |
|---|---|---|---|---|---|
| **X9B000** | USB HID, `05bd:1379` | machine keys, softkeys | yes | yes | works |
| **X9A000** | RS-485, 250 kbaud, 9-bit addressing | machine panel (45 keys incl. softkeys), **41-key NC keypad** | yes | none (the keyboard has no LEDs) | works (RS-232: not yet) |

## The keyboards

**X9A000** (serial): machine panel and NC keypad, every key with its key number:

![EMCO X9A000: machine panel and NC keypad with the key number of every key](drawings/emco_x9a000.svg)

**X9B000** (USB), machine panel with the key codes of the USB protocol:

![EMCO X9B000: machine panel with the key code of every key](drawings/emco_x9b000_codes.svg)

The machine keys of both keyboards use **the same codes** (SKIP `80`, RESET `90`, CYCLE START `A1` …), so one
driver serves both. The drawings are redrawn from photos without manufacturer badges
(`drawings/gen_x9b000_svg.py`, `drawings/gen_x9a000_svg.py`).

## Using them with LinuxCNC

The driver is a HAL userspace component in Python: [`linuxcnc/emco_panel.py`](linuxcnc/emco_panel.py).

1. Copy `linuxcnc/emco_panel.py` into your config directory and load it from a HAL file:
   `loadusr -Wn emco-panel python3 emco_panel.py`. A complete example that nets the pins to halui (mode, jog,
   cycle start/stop, overrides, homing) is the config of this repository:
   [`emco_panel.hal`](../linuxcnc/emco_pc_turn50_7i76eu/emco_panel.hal).
2. Settings go in the INI section `[EMCO_PANEL]` (the component reads `INI_FILE_NAME`):

   ```ini
   [EMCO_PANEL]
   PANEL = usb                  # usb = X9B000, rs485 = X9A000
   SERIAL_PORT = /dev/serial/by-id/usb-...   # X9A000 only: the USB-RS-485 adapter
   MODE_0 = ref                 # mode selector positions 0..11: ref, jog, inc:<mm>, auto, mdi, ...
   JOG_SPEED = 300
   JOG_SPEED_RAPID = 750
   SPINDLE_OVERRIDE_STEP = 5
   PRESS_FEEDBACK = 1           # X9B000: light a key's LED while it is pressed
   ```

   All options with their defaults: the header of `emco_panel.py` and the `[EMCO_PANEL]` section of
   [`emco_pc_turn50_7i76eu.ini`](../linuxcnc/emco_pc_turn50_7i76eu/emco_pc_turn50_7i76eu.ini).
3. **X9B000:** install the udev rule [`linuxcnc/60-emco-panel.rules`](linuxcnc/60-emco-panel.rules) to
   `/etc/udev/rules.d/` (hidraw access for group `plugdev`). Plugging the panel in is picked up within a second.
4. **X9A000:** `python3-serial`, the user in group `dialout`, and a USB-RS-485 adapter that does 250 000 baud
   (worked out with a CH340 module). On Linux the driver sends the 9th bit with mark/space parity, elsewhere
   with even/odd parity per byte; so far it has been tested with the latter. Wire the keyboard's **left**
   9-pin connector: A, B and GND (they come from the keyboard's LTC485: pin 6 = A, pin 7 = B, pin 5 = GND).
   If it does not answer, swap A and B. Give the keyboard a **stable supply**: it drops off the bus when the
   supply connector is loose, and keys only register with a steady supply.

**Pins** (prefix `emco-panel.`): `connected`, `key.<name>` for every key (names in the drawings' order, e.g.
`key.cycle-start`, `key.nc-7-x`), `led.<name>` (X9B000 only; the X9A000 has no LEDs), `mode-pos`, `feed-pos`, `feed-override-counts`,
`spindle-override-counts`, jog pins for axes and joints, homing and program pulses for halui. The complete list
is in the header of `emco_panel.py`. All functions go through halui, so LinuxCNC's own interlocks apply.

## Using them without LinuxCNC

[`PROTOCOL.md`](PROTOCOL.md) describes both protocols at the byte level: USB reports, the RS-232 telegram
format from EMCO's PC software, and the RS-485 bus as observed (frames, start sequence, key table, error codes,
codes of every key and knob). `Rs485Panel` and `Panel` in `emco_panel.py` are small, self-contained classes that
can be lifted into other programs.

## Files

| Path | What |
|---|---|
| `PROTOCOL.md` | protocols of both keyboards, hardware notes, what was tested |
| `linuxcnc/emco_panel.py` | LinuxCNC HAL component (both keyboards) |
| `linuxcnc/60-emco-panel.rules` | udev rule for the X9B000 |
| `drawings/` | SVG drawings of both keyboards and their generators |
| `tools/emco_panel_probe.py` | X9B000: the unattended command search that found the USB start command |
| `tools/emco_x9a_start.py` | X9A000 on RS-232: WinNC's start sequence (needs EMCO's key table from your own WinNC) |
| `tools/emco_x9a_rs485.py`, `tools/emco_x9a_probe.py` | X9A000: early RS-485 line-format and command searches |

## Help wanted

- **X9A000 on RS-232:** the keyboard stays silent there so far.
- **Other variants:** mill keyboards and other EMCO panels probably use the same protocols with other keys.
  Reports with key numbers (press every key and note the code) are welcome.

## Legal

EMCO, SIEMENS, SINUMERIK and Rafi are trademarks of their owners; this work is not affiliated with or endorsed
by them. The protocols were worked out for interoperability; no EMCO, Siemens or Rafi software, firmware or data
files are included. See [`NOTICE.md`](../NOTICE.md). License: GPLv3 ([`LICENSE`](../LICENSE)).

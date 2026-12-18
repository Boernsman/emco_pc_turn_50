# bitcrush_lathe: QtVCP screen for the EMCO PC Turn 50 retrofit

![Layout preview](../../../../../docs/images/bitcrush_lathe_preview.png)

*Rendering of this layout and stylesheet with sample values. Regenerate it after layout changes:
`python3 build/qtvcp/render_preview.py` (needs PyQt5, no LinuxCNC). It also writes the Settings page,
`docs/images/bitcrush_lathe_settings.png`. The toolpath preview and program listing are drawn by the script.*

This is a 1280×800 touch screen for LinuxCNC **2.9.x** QtVCP (PyQt5). It follows the
`Main.dc.html` mockup: a top bar, three columns (DRO and spindle | preview and
program | tool, overrides and jog step) and a bottom action bar. The colours are a dark
theme with accent `#F5A524`.

| File | Purpose |
|---|---|
| `bitcrush_lathe.ui` | Qt Designer layout. It uses stock `qtvcp.widgets` classes only |
| `bitcrush_lathe.qss` | Stylesheet. Loaded automatically because it has the screen's name |
| `bitcrush_lathe_handler.py` | Handler: tabs, pills, G96/G97, turret, progress, parts, single block, EMCO machine I/O, panel softkeys F1–F8 (pins `softkey-1..8`) |
| `build/qtvcp/gen_ui.py` (repository root) | Generator for the .ui. Edit the layout there, then run `python3 build/qtvcp/gen_ui.py > linuxcnc/emco_pc_turn50_7i76eu/qtvcp/screens/bitcrush_lathe/bitcrush_lathe.ui` |

## Install

This screen is the default GUI of `emco_pc_turn50_7i76eu.ini` and `sim.ini`. `setup.sh` copies it to
`~/linuxcnc/configs/emco_pc_turn50_7i76eu/qtvcp/screens/bitcrush_lathe/`, where QtVCP finds it, and installs the
fonts (`fonts-inter`, `fonts-jetbrains-mono`). Instead of installing them system wide you can also put the Inter
and JetBrains Mono .ttf files into `bitcrush_lathe/fonts/`. If the fonts are missing, Qt falls back to the default
sans and mono fonts. The layout still works.

### INI keys

The EMCO INIs already set these. General reference (the EMCO config starts in radius mode, `G8`):

```ini
[DISPLAY]
DISPLAY = emco-qtvcp -f bitcrush_lathe  # bin/emco-qtvcp: scaled to the monitor; -f fullscreen, -m maximised
SCREEN_SCALE = auto                     # or a factor, 1 = no scaling
# add -d for debug output:  DISPLAY = qtvcp -d bitcrush_lathe
LATHE = 1                      # required: XZ preview (views 'y'/'y2'), lathe tool table columns
PREFERENCE_FILE_PATH = WORKINGFOLDER/bitcrush_lathe.pref
MDI_HISTORY_FILE = mdi_history.dat
PROGRAM_PREFIX = ~/linuxcnc/nc_files
MAX_SPINDLE_0_SPEED = 3000     # scales the spindle speed bar
DEFAULT_SPINDLE_0_SPEED = 500  # used by the CW / CCW buttons in manual mode
MAX_FEED_OVERRIDE = 1.5
MAX_SPINDLE_0_OVERRIDE = 1.5
MIN_SPINDLE_0_OVERRIDE = 0.5
DEFAULT_LINEAR_VELOCITY = 5    # units/s, jog-rate slider default
MAX_LINEAR_VELOCITY = 50
INCREMENTS = 0.1mm, 0.01mm, 0.001mm   # the four JOG STEP buttons set their own values

[KINS]
JOINTS = 2
KINEMATICS = trivkins coordinates=XZ

[TRAJ]
COORDINATES = X Z
LINEAR_UNITS = mm

[RS274NGC]
# G7 = diameter mode, so the X DRO, preview and program X words are diameters
RS274NGC_STARTUP_CODE = G7 G18 G21 G40 G49 G54 G80 G90 G94 G97

[EMCIO]
TOOL_TABLE = tool.tbl          # lathe-style table (X/Z offsets, D = 2 × nose radius, Q orientation)
```

**Diameter mode.** The X DROs follow G7/G8 (`DROLabel` default `display_as_per_m7m8`). When
G7 is active they show twice the radius, and the label beside X reads `DIAMETER` or `RADIUS`
(`StateLabel diameter_mode_status`). To always show diameter whatever the G code, set
`always_display_diameter = true` on `dro_x`, `dro_x_mach` and `dro_x_dtg`.

**Back-tool turret.** If the turret sits behind the spindle centre line, change
`gcodegraphics._view` and `btn_view_xz.view_type_string` from `y` to `y2`. QtVCP uses this
inverted-X lathe view. `BACK_TOOL_LATHE` is an AXIS-only INI key.

### HAL pins created by the screen (component `bitcrush_lathe`)

| Pin | Dir | Notes |
|---|---|---|
| `bitcrush_lathe.belt2`, `belt3` | out bit | Belt step selector in the spindle card → `mux-belt.sel0/sel1` (belt 1 = neither). Locked while the spindle turns |
| `bitcrush_lathe.light` | out bit | Light button (bottom bar) → `work-light` → OUTPUT10, LED strip -E1 |
| `bitcrush_lathe.turret-station` | in s32 | `emco-turret.0.station`. The turret graphic shows this station; while it is 0 it falls back to the tool number |
| `bitcrush_lathe.estop-ok`, `estop-s1`, `door`, `gearcover`, `x-limit-ok`, `z-limit-ok` | in bit | Machine status grid (Settings page): high = OK (green), low = red |
| `bitcrush_lathe.x-home`, `z-home`, `x-bero`, `z-bero`, `turret-referenced`, `turret-strobe`, `turret-sync`, `drive-ni`, `drive-ia-md` | in bit | Machine status grid: high = blue |
| `bitcrush_lathe.turret-fault` | in bit | Machine status grid: high = red |
| `bitcrush_lathe.parts-done` | out s32 | Number of completed program runs. Resets when a file is loaded. Also shown by the job status web page |
| `bitcrush_lathe.slider_ov_feed` / `_rapid` / `_spindle`, `slider_jog_rate` | out float | Created automatically by `StatusSlider` (default `halpin_option`) |

The nets are in `../../../postgui.hal`. They replace the AXIS pyVCP panel (`panel.xml` + `postgui_axis.hal`,
still usable as a fallback).

## Widget mapping

| Mockup | QtVCP widget |
|---|---|
| E-STOP | `ActionButton estop_action` (checkable, red fill while in estop) |
| (not in mockup) POWER | `ActionButton machine_on_action`, added because the mockup has no machine-on control |
| Pills MACHINE ON / HOMED / `G54 · mm · G18` | `QLabel`s filled by the handler from STATUS signals |
| Mode tabs | checkable `QPushButton`s → `stack_pages`. Manual/MDI/Auto also switch the LinuxCNC mode when on and idle |
| X / Z DRO | `DROLabel` (ref 1 = work, 0 = machine, 2 = DTG), axis index 0 / 2 |
| Touch off | `AxisToolButton`: a menu with Zero, Set (calculator dialog), Divide by 2, Set to last |
| Zero | `ActionButton zero_axis_action` + `axis_letter` |
| Spindle rpm / cmd | `StatusLabel actual_spindle_speed_status` / `requested_spindle_speed_status`. Vc comes from `actual_surface_speed_status` |
| G97 / G96 segment | Two `QLabel`s that the handler highlights on the `css-mode` signal (display only) |
| CCW / Stop / CW | `ActionButton spindle_rev/stop/fwd_action` |
| Preview | `GCodeGraphics` with `_view = y` (XZ). XZ = `view_change_action 'y'`, Clear = `'clear'`, Fit = handler |
| Program listing | `GcodeDisplay`. The **Files** button switches the card to a `FileManager` |
| Tool number / comment / offsets | `StatusLabel tool_number_status`, `tool_comment_status`, `tool_offset_status` (index 0 / 2) |
| Turret | `TurretWidget`, a small QPainter widget in the handler, placed into `turret_holder` |
| Feed / Rapid / Spindle overrides | `StatusSlider feed_rate / rapid_rate / spindle_rate` + `StatusLabel *_override_status` |
| Jog step Cont / 0.1 / 0.01 / 0.001 | `ActionButton jog_incr_action` (`incr_mm_number`, `incr_imperial_number`, 0 = continuous) |
| Cycle start / Feed hold / Stop | `ActionButton run_action / pause_action (checkable) / abort_action` |
| Single block | Handler `QPushButton`. While it is checked, Cycle Start sends `AUTO_STEP` (as AXIS's Step does) |
| M1 Opt. stop / Coolant | `ActionButton optional_stop_action / flood_action` (checkable) |
| Bar feeder → **Light** | The PC Turn 50 has no bar feeder, so this button switches the LED strip (`light` pin) |
| (not in mockup) Belt 1/2/3 | Checkable `QPushButton`s in the spindle card, handler pins `belt2`/`belt3` |
| (not in mockup) Machine status | `QLabel` grid on the Settings page, coloured by the handler from HAL in pins |
| Manual page | `ActionButton jog_joint_pos/neg_action` (X+/X−/Z+/Z−), jog-rate `StatusSlider`, Home all |
| MDI page | `MDIHistory` (it already contains an `MDILine`) + a Send button |
| Tools / Offsets | `ToolOffsetView` / `OriginOffsetView`. These pages hide the preview card so the table gets the full column |
| Settings | Home / Unhome / Load / Exit, `MachineLog`, `ScreenOptions` (dialogs, notifications, prefs) |

## Faithful vs. approximate

**Faithful:** overall grid (56 px top bar, 380 / flex / 300 columns, 12 px gaps, 84 px bottom bar),
colours, radii, card styling, 56 px mono DRO, 44 px spindle readout, 32 px accent tool number,
green/blue/accent override bars, jog-step selection styling, bottom-bar button sizes and colours.

**Approximate / changed:**
- Touch targets are at least 44 px, as the brief asks. This makes the small buttons (Touch off, Zero,
  XZ, Fit, Clear) and the tabs taller than the mockup's 32 / 36 px.
- The override bars are `QSlider`s with a 10 px groove and a round handle. The mockup draws plain bars.
- The logo is a plain accent square without the SVG glyph.
- The preview is the real LinuxCNC OpenGL backplot. Its stock rendering (grid, stock outline,
  tool shape) differs from the SVG sketch. Feed and rapid colours are set to accent and muted grey.
- The current G-code line is shown by the QScintilla marker colour (`#2A2418`). There is no left
  accent stripe.
- The pills have a 13 px radius instead of 999 px. QSS has no pill radius.
- Letter-spacing on the caps labels is ignored, because Qt QSS does not support it.
- The sub-line under the file name shows `Parts N · run hh:mm:ss`. It has no `37 / 200` target
  and no time estimate, because LinuxCNC provides no data for those.
- The added parts are a POWER button and a **Files** button in the preview header.
- The turret is drawn with the active station at the 3 o'clock cutting position. The number of stations
  comes from `[TURRET]STATIONS` (6), the active station from `emco-turret.0.station`.

## Known limitations / TODO
- **Turret:** display only. The tool change itself is done by `emco_turret.comp` (`turret.hal`).
  `toolDialog_option` is off on purpose.
- **Belt selector:** starts at belt 1 like the pyVCP panel did. The choice is not saved, so check it after every start.
- **Part counter:** counts every auto-mode run that returns to idle without Stop, E-stop or
  machine-off. A program error that stops the interpreter also counts. Use an M-code/HAL counter if you need exact counts.
- **Single block:** this is a screen-side mode. Hardware cycle-start buttons (halui) are not
  affected.
- **Keyboard jogging:** not implemented (no `processed_key_event__`). The screen is meant for touch.
- **G96/G97 segment:** display only. Use MDI or the program to change the mode.
- **Fit:** calls `GCodeGraphics.set_current_view()`. This re-applies the XZ view and zooms to the program extents.
- The `M1 Opt. stop` button is disabled in Auto mode. This is stock `ActionButton` behaviour. Set it before starting the program.
- Not tested on a running LinuxCNC. The .ui was checked by loading it with stub widget classes,
  and every custom property was checked against the 2.9 widget source.

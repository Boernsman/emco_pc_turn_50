# LinuxCNC configuration – EMCO PC Turn 50 with Mesa 7I76EU

Matches the wiring in `schematic/EMCO_PC_Turn_50_V2_Mesa7I76EU.qet` and `schematic/MESA_7I76EU_SIGNALMAP.md`.
LinuxCNC **2.9.1 or newer** (first version with 7I76EU support). The card shows up as board
`7i76e`, so every HAL name starts with `hm2_7i76e.0.` — checked against a real 7I76EU
`halcmd show all hm2` dump, including the 7I76EU-only parameters `output_source`, `output_sink`, `spinmode`.

| File | Content |
|---|---|
| `emco_pc_turn50_7i76eu.ini` | machine: X radius 0..48 mm, Z −228..0 mm, lathe display, 7I76EU at 10.10.10.10 |
| `emco_pc_turn50_7i76eu.hal` | hostmot2/hm2_eth, stepgens X/Z/spindle, encoder, E-stop monitoring, output modes |
| `turret.hal` + `emco_turret.comp` | tool turret sequencing (realtime component) |
| `qtvcp/screens/bitcrush_lathe/` + `postgui.hal` | QtVCP touch screen (1280×800, default GUI): DRO, spindle with belt selector, preview, turret, overrides, light, machine status. See its README |
| `job_status_server.py` | job status web page with a software STOP button, port 8080 (systemd service `emco-job-status`) |
| `systemd/` | user services: `emco-job-status` (web page, from boot) and `emco-linuxcnc` (LinuxCNC after desktop login), default settings |
| `panel.xml` + `postgui_axis.hal` | AXIS fallback: pyVCP status panel (E-stop chain, door, limits, references, turret, spindle, belt selector) |
| `sim.ini`, `sim.hal`, `sim_turret.hal`, `emco_turret_sim.comp` | simulation without the card: same machine values, simulated turret decoder and spindle |
| `tool.tbl` | 6 turret stations |
| `setup.sh` | PC setup: packages, network port, card check, config install |

## Install

**Operating system.** linuxcnc.org's PC image is `linuxcnc_2.9.9-amd64.hybrid.iso` (Debian 13 Trixie, PREEMPT_RT,
4.3 GB, https://www.linuxcnc.org/iso/). It has no published checksum. Write it to a USB stick (`dd` to the raw
device, or balenaEtcher), boot the PC from it and install. The stick holds everything the install needs, so
the installer does not need the internet: if it cannot reach a mirror ("Bad archive mirror" / "Fehlerhafter
Archiv-Spiegel"), go back and answer **No** to "Use a network mirror?" ("Einen Netzwerkspiegel verwenden?").
With two network ports, plug the internet cable in, not the Mesa cable, and pick that port as the primary
interface. After the install, connect to the internet and give apt the Debian sources if it has only the
stick (`/etc/apt/sources.list`):

    deb http://deb.debian.org/debian trixie main contrib non-free-firmware
    deb http://deb.debian.org/debian trixie-updates main contrib non-free-firmware
    deb http://security.debian.org/debian-security trixie-security main contrib non-free-firmware

Comment out the `deb cdrom:` line. The image also adds the QtPyVCP and EtherLab (EtherCAT) package sources,
whose signing keys are stale or expired, so `apt update` fails with "missing key" or "Expired" and the
installer reports a bad mirror. This machine needs neither (the screen is QtVCP, which ships with LinuxCNC; the
Mesa card is not EtherCAT): switch them off with
`for f in $(sudo grep -rliE 'qtpyvcp|etherlab' /etc/apt/sources.list.d/); do sudo mv "$f" "$f.disabled"; done`.
During the install, do the same on `/target/etc/apt/sources.list.d/` from the Ctrl+Alt+F2 shell, then
`rm -f /var/run/chroot-setup.lock` and repeat the failed step. Then update to 2.9.10: `sudo apt update && sudo apt full-upgrade`.
`setup.sh` also needs the internet, for `mesaflash` and `linuxcnc-uspace-dev`. The packages apt installs are
signed.


**Card address.** The 7I76EU gets its own subnet, 10.10.10.0/24, so it cannot collide with a 192.168.1.x
home or company network. Set jumper **W13 down, W14 up**: the card then takes its IP from the EEPROM, which is
10.10.10.10 as shipped (manual p.4). The PC's Mesa port gets 10.10.10.100/24. To use another subnet (e.g. if the
company network uses 10.10.10.x), run `mesaflash --device 7i76eu --addr 10.10.10.10 --set ip=<new>`, power-cycle the
card, change `[HOSTMOT2]IPADDR` in the INI and run `setup.sh` again. It reads the address from the INI and refuses to
continue if another port of the PC is already in that subnet. If the EEPROM address is unknown, set W13/W14 both down
(the card answers at the fixed 192.168.1.121), give the Mesa port a temporary 192.168.1.100/24 with the company
network unplugged, and write the address with `mesaflash --device 7i76eu --addr 192.168.1.121 --set ip=10.10.10.10`.
Then put W14 back up and power-cycle the card.

On the LinuxCNC PC (LinuxCNC 2.9.x ISO, Debian 13 Trixie or 12 Bookworm), with the 7I76EU powered and cabled to its own network port:

```sh
git clone https://github.com/Boernsman/emco_pc_turn_50.git
cd emco_pc_turn_50/linuxcnc/emco_pc_turn50_7i76eu
ip -br link                      # find the port the 7I76EU is plugged into
./setup.sh --iface enp3s0        # your interface name; --dry-run shows what it would do
```

`setup.sh` checks the LinuxCNC version, installs `mesaflash` and `linuxcnc-uspace-dev`, gives the port
10.10.10.100/24 (NetworkManager connection `mesa-7i76eu`, no gateway, interrupt coalescing off), pings the card
and reads its firmware, copies this config to `~/linuxcnc/configs/emco_pc_turn50_7i76eu` and compiles the turret
component. It asks before touching an existing connection or config. Then:

```sh
latency-histogram --nobase --sbinterval 25000      # 10 min; worst case far below the 1 ms servo period
linuxcnc ~/linuxcnc/configs/emco_pc_turn50_7i76eu/emco_pc_turn50_7i76eu.ini   # bench start, machine NOT connected
```

The firmware check should show 5 step generators, 1 encoder and 1 smart-serial channel; otherwise flash the
standard image from Mesa's `7i76eu.zip` (`mesaflash --device 7i76eu --addr 10.10.10.10 --write <file>.bin`).

## Simulation

`linuxcnc ~/linuxcnc/configs/emco_pc_turn50_7i76eu/sim.ini` runs the same machine configuration without the
7I76EU: axes and spindle are simulated, homing happens in place, all safety inputs read "OK", and the real
turret component drives a simulated decoder (one STROBE per station, SYNC at station 1). Use it to try the
screen, the belt selector, the job status page and `T`/`M6` tool changes before the card arrives.

## Screen

The GUI is the QtVCP screen `bitcrush_lathe`, fullscreen, built for a 1280×800 touch display. It is started by
`bin/emco-qtvcp` (`DISPLAY = emco-qtvcp -f bitcrush_lathe`), which scales the whole layout to the monitor with
`QT_SCALE_FACTOR`: `[DISPLAY]SCREEN_SCALE = auto` takes the largest factor that keeps 1280×800 on screen
(2560×1440 → 1.8), a number fixes it, `1` turns it off. The handler adapts the OpenGL preview to the scale. Belt selector: spindle card. Light: bottom bar. E-stop chain, door, limits, references, turret and
drive status: **Settings** page. To go back to AXIS with the pyVCP panel, set `DISPLAY = axis`, add
`PYVCP = panel.xml` and use `POSTGUI_HALFILE = postgui_axis.hal` (comment in `[DISPLAY]`).

## Job status web page

`job_status_server.py` runs as the systemd user service `emco-job-status` (see below) and serves `http://<LinuxCNC PC>:8080/`:
program, progress (line / total), run time, part count, machine state, X/Z position, spindle, tool and
overrides, refreshed every second. JSON for other tools: `/api/status`. Status is only read (`linuxcnc.stat()`
and HAL pin values); the GUI's error channel is never touched.

**STOP button** (`--allow-estop`, set in the INI): one tap puts LinuxCNC into E-STOP, the same as the screen's
E-STOP button. `drives-enable` (OUTPUT1), the spindle and the coolant go off. This is a **software stop, not an
emergency stop**: it does not open the hardwired chain S1 → K1/K2, and it depends on the network, the browser,
the server and LinuxCNC. The red E-stop buttons on the machine stay the emergency stop. The page can only stop:
there is no reset, machine-on or start, so the machine can only be restarted at the machine. Every request is
logged with the client address in the LinuxCNC terminal. Cross-site requests are refused (JSON body + same-origin
check), so a foreign web page opened on the shop network cannot trigger it. Without `--allow-estop` the button
is hidden and the server is read-only (every method except GET/HEAD → 405). The options are set in
`~/.config/emco-pc-turn50/job-status.env`.

**Camera:** with a USB camera on the PC, the page shows a CAMERA card with its live picture (`/camera.mjpg`, one
picture: `/camera.jpg`). The camera is found automatically (`/dev/v4l/by-id`, then the first `/dev/video*` that can
capture), also when it is plugged in while the server runs; without a camera the card is hidden. `ffmpeg` runs only
while somebody watches (stopped 10 s after the last viewer, at most 4 viewers) and at nice 19. Cameras that deliver
MJPEG are passed through without re-encoding, about 1 MB/s at 1280x720 and 10 fps; others are encoded by ffmpeg.
Options in `job-status.env`: `--camera auto|off|/dev/videoN`, `--camera-size 1280x720`, `--camera-fps 10`.

**Send job** (`--allow-upload`, on by default in `job-status.env`): drop a G-code file on the page (or choose one)
and it is stored in `~/linuxcnc/nc_files`; the page lists the files there. Only `.ngc .nc .tap .gcode`, up to
20 MB, plain file names; an existing file is only replaced after a confirmation. The page **never loads or starts**
a program: open it at the machine (Files). Uploads from other web sites are refused, every upload is logged.

There is no login: anyone who can reach port 8080 can see the status, the camera picture, send jobs and press STOP. Only serve it on a trusted
shop network (the 7I76EU port has no gateway, so the page is served on the PC's normal network). `--host
127.0.0.1` limits it to the PC itself, and `systemctl --user disable --now emco-job-status` turns it off. To try
the page without LinuxCNC: `./job_status_server.py --demo --allow-estop`.

## Sending jobs to the lathe

LinuxCNC opens programs from `~/linuxcnc/nc_files` (`[DISPLAY]PROGRAM_PREFIX`); the screen's **Files** page starts
there. Three ways to get a file there from another computer:

- **Job status page:** "Send job" on `http://<lathe PC>:8080/` (drag the file onto it). See above.
- **Network share** (`./setup.sh --samba`, or `--only-samba` on an installed PC): `nc_files` as a folder in
  Finder (`smb://<lathe PC>/nc_files`) or Windows Explorer (`\\<lathe PC>\nc_files`), user = the LinuxCNC user,
  password set during setup (`sudo smbpasswd <user>` changes it). A CAM program can post straight into it. No
  guest access; NetBIOS is off, so connect by IP or name. Undo: remove the block between the
  `emco-pc-turn50 nc_files` markers in `/etc/samba/smb.conf` (backup: `smb.conf.emco-bak`).
- **scp / USB stick:** `scp part.ngc <user>@<lathe PC>:linuxcnc/nc_files/`, or open the file from the stick
  (`/media/<user>/...`) in the Files page.

Nothing is loaded or started remotely: the operator opens the program at the machine.

## Security

The PC is meant for a trusted shop network, never for the internet (no port forwarding). On that network,
`./setup.sh --harden` (or `--only-harden` on an installed PC) does three things:

- **SSH keys only**, no root login: `/etc/ssh/sshd_config.d/50-emco-harden.conf`, written only if
  `~/.ssh/authorized_keys` already holds a key (`ssh-copy-id` from your computer first) and checked with `sshd -t`.
  Keep the running session open and test a new login before closing it.
- **Firewall for incoming traffic** (service `emco-firewall`, own nftables table `emco_harden`, rules in
  `/etc/emco-firewall.nft`): SSH (22), the job status page (8080) and Samba (445) only from the shop network
  (taken from the default route, or `--allow-net 192.168.1.0/24`), the Mesa port open, everything else dropped.
  The 7I76EU driver's own rules are not touched. Undo: `sudo systemctl disable --now emco-firewall`.
- offers to change this user's password (used for sudo; give Samba its own with `sudo smbpasswd <user>`).

The job status page has no login: anyone on the allowed network can see it, press STOP and send jobs. On a shared
network, remove `--allow-estop` / `--allow-upload` from `~/.config/emco-pc-turn50/job-status.env` or bind it to
the PC itself (`--host 127.0.0.1`). Install security updates by hand (e.g. monthly), not unattended in the middle
of a job.

## Autostart (systemd)

`setup.sh` installs systemd **user** services. They run as the LinuxCNC user, because LinuxCNC is a desktop
program and the web page reads LinuxCNC's shared memory:

| Unit | Starts | Does |
|---|---|---|
| `emco-job-status.service` | at boot (lingering is on: `loginctl enable-linger`) | job status web page. Shows "offline" until LinuxCNC runs. Restarts if it dies |
| `emco-desktop.target` | after desktop login, by `~/.config/autostart/emco-desktop.desktop` | marks the desktop as up (XFCE on the LinuxCNC ISO does not start `graphical-session.target`). The autostart entry first hands `DISPLAY` etc. to systemd |
| `emco-linuxcnc.service` | with `emco-desktop.target`, if enabled | `linuxcnc <INI>`. **No automatic restart**: after an exit or crash the machine stays stopped (7I76EU watchdog) until someone starts LinuxCNC again, and it always comes up in E-STOP |

Settings (created once by `setup.sh`, never overwritten):

- `~/.config/emco-pc-turn50/linuxcnc.env`: `LINUXCNC_INI=`, the real config by default, or `sim.ini`.
- `~/.config/emco-pc-turn50/job-status.env`: `JOB_STATUS_ARGS=--port 8080 --allow-estop`.

```sh
systemctl --user status emco-linuxcnc emco-job-status
journalctl --user -u emco-linuxcnc -f            # LinuxCNC terminal output
systemctl --user stop emco-linuxcnc              # e.g. before starting sim.ini by hand
systemctl --user disable emco-linuxcnc           # no LinuxCNC at login (setup.sh --no-autostart)
systemctl --user restart emco-job-status         # after editing job-status.env
```

For LinuxCNC to come up after power-on without anyone logging in, the desktop needs automatic login:
`./setup.sh --autologin` sets it up for LightDM (the LinuxCNC ISO's display manager) after asking. Anybody at the
PC then gets this user's desktop without a password. It also offers to make the PC a kiosk that never locks or
sleeps: screen saver, screen lock and blanking off (XFCE, for this user), the XFCE power manager not
started (`~/.config/autostart/xfce4-power-manager.desktop`, `Hidden=true`; the power button then shuts down
cleanly via systemd-logind) and `sleep`/`suspend`/`hibernate` targets masked (`sudo systemctl unmask ...` undoes it).

At login the Mesa port can come up a few seconds after the desktop, so the service first runs
`bin/emco-wait-card`: it waits up to 60 s until the card (`[HOSTMOT2]IPADDR`) answers a ping, then starts
LinuxCNC either way (no wait for `sim.ini`). If the card is still missing (no link, so no 10.10.10.100),
LinuxCNC stops at start-up with `hm2_eth: ERROR: can't connect: Network is unreachable`. Connect and power
the card, or `systemctl --user disable emco-linuxcnc` until it is. If the card is found but HAL stops at
`7i76.0.0.output_source not found`, the card's field I/O has no power: 24 V on TB1 VFIELD (`-G10`, `-F1`).

## EMCO machine keyboard (USB or RS-485)

Both EMCO machine keyboards work as a second control panel next to the touch screen: the **X9B000** on USB
(default) and the serial **X9A000** on RS-485 (`[EMCO_PANEL]PANEL = rs485`, `SERIAL_PORT` = a USB-RS-485 adapter,
user in group `dialout`). Driver, protocols, wiring and drawings of both are in their own folder,
[`emco_keyboards/`](../../emco_keyboards/README.md); this config loads the driver `emco_panel.py` (a link into that
folder) with `emco_panel.hal` in the real and the sim config. Without a keyboard nothing changes
(`emco-panel.connected` stays false); plugging it in is picked up within a second.

| Panel | LinuxCNC |
|---|---|
| Mode selector | REF / JOG / INC 1…10000 → manual, AUTO → auto, MDA → MDI (positions: `[EMCO_PANEL]MODE_0..11`) |
| +X −X +Z −Z | JOG: jog while held (RAPID held = `JOG_SPEED_RAPID`); INC: one increment; REF: home that axis |
| Reference point key | REF: home all |
| CYCLE START / CYCLE STOP / RESET | run (AUTO) or resume / pause / abort |
| FEED STOP / FEED START, SBL | pause / resume, one block |
| SKIP, OPT STOP, coolant key | toggle block delete, optional stop, flood (LED shows the state) |
| SPINDLE START / STOP, spindle −, 100 %, + | spindle forward / stop (manual mode), spindle override in 5 % steps |
| Feed override knob | feed override 0–120 % (**0 % stops all motion**, as on the Siemens control) |
| Softkeys F1–F8 | screen pages Manual, MDI, Auto, Tools, Offsets, Settings (view only), F7 file browser, F8 fit preview |

LEDs: CYCLE START = program running, CYCLE STOP / FEED STOP = paused, SKIP / OPT STOP / coolant = state,
SPINDLE START = spindle on; any key lights while pressed (`PRESS_FEEDBACK`). All other keys (chuck,
tailstock, door, turret, conveyor, AUX, DRY RUN, 1x, M/▲/>/☰ softkeys) only drive `emco-panel.key.<name>` for
your own nets. Everything goes through halui, so LinuxCNC's interlocks apply (no jog in AUTO, no run
while not homed, …). `setup.sh` installs the udev rule `udev/60-emco-panel.rules` (group plugdev).

## Look of the PC (branding)

`./setup.sh --only-branding` (or `--branding` together with the other steps) makes the PC look like a machine
control rather than a Debian desktop. The files are in `branding/`, generated by `build/branding/gen_wallpaper.py`.

| Where | What |
|---|---|
| Desktop (this user) | Wallpaper (bitcrush logo over a neon horizon; `wallpaper_<screen>.png`, or the largest one shown zoomed), Adwaita-dark theme, no desktop icons, no notification pop-ups, auto-hiding panels, mouse pointer hidden after 3 s idle (`unclutter-xfixes`) |
| Login screen (sudo) | Same wallpaper, dark theme: `/etc/lightdm/lightdm-gtk-greeter.conf.d/50-emco.conf` |
| Boot (sudo) | Plymouth theme `emco-pc-turn50` (wallpaper + orange progress bar), GRUB menu hidden, `splash` on the kernel command line: `/etc/default/grub.d/50-emco.cfg` |

**To get the GRUB menu back** (other kernel, recovery): press `Esc` repeatedly right after power-on, or delete
`/etc/default/grub.d/50-emco.cfg` and run `sudo update-grub`. Back to the Debian splash:
`sudo plymouth-set-default-theme -R debian-theme`. Another screen size:
`python3 build/branding/gen_wallpaper.py --size 1280x800`.

## Spindle belt steps

The FRC main drive is speed-controlled by its CLK frequency, so the pulses per spindle revolution depend on the
belt step. Select the fitted belt in the spindle card of the screen (belt 1 after start-up; locked while the spindle turns); `[SPINDLE_0]BELT1/2/3_SCALE`
hold the CLK pulses per spindle revolution for each step (placeholders, measure with a tachometer).

## Limit switches

New NC end-of-travel switches, both ends of an axis in series: X on INPUT12, Z on INPUT13 (high = OK). LinuxCNC
stops the axis when the chain opens; a broken wire looks like a tripped switch.

## Self check (Selbsttest)

`bin/emco-selfcheck` walks the operator through the machine, German and English on every line. Run it on the PC
while LinuxCNC runs:

```sh
~/linuxcnc/configs/emco_pc_turn50_7i76eu/bin/emco-selfcheck              # everything, in order
~/linuxcnc/configs/emco_pc_turn50_7i76eu/bin/emco-selfcheck --list       # check names
~/linuxcnc/configs/emco_pc_turn50_7i76eu/bin/emco-selfcheck --only estop,door,machine,spindle
```

1. **Network** (automatic): Mesa port in the card's /24, link, NetworkManager connection `mesa-7i76eu`, interrupt
   coalescing off, card loaded in HAL with its field I/O, watchdog not bitten. While LinuxCNC runs, `hm2_eth`
   blocks all other traffic to the card, so the card is only pinged when LinuxCNC is not running. A failure here
   ends the run.
2. **Inputs** (operator acts, the script watches the input):

   | Check | Input | Expected |
   |---|---|---|
   | `estop` | INPUT4 chain, INPUT7 -S1 aux | HIGH released and reset, both LOW while -S1 is pressed |
   | `door` / `gearcover` | INPUT5 / INPUT6 | HIGH closed, LOW open |
   | `xref` / `zref` | INPUT0 / INPUT2 | LOW free, HIGH actuated |
   | `xbero` / `zbero` | INPUT1 / INPUT3 | changes with steel in front and back (NPN polarity not asserted) |
   | `xlimit` / `zlimit` | INPUT12 / INPUT13 | HIGH both free, LOW while either is actuated |
   | `encoder` | encoder 00 | counts and index change when the chuck is turned by hand |
   | `drive` | INPUT10 / INPUT11 | levels recorded only (meaning not verified) |

3. **Actuators**: each one only after the operator answers yes, and only if `estop` and `door` **passed in the
   same run** (otherwise BLOCKED). While one runs, an open door, an open E-stop chain or any key stops everything
   (spindle off, pump off, motion aborted).

   | Check | Does | Confirmed by |
   |---|---|---|
   | `light` | OUTPUT10 on, then off. The screen's Light button drives `work-light`, so the output is unlinked for the test and always linked back | operator |
   | `machine` | E-STOP reset + machine ON in LinuxCNC (skipped if already on) | task state |
   | `pump` | M8 (flood on) → OUTPUT8 → -K10, then M9 | OUTPUT8 level + operator |
   | `jogx` / `jogz` | joint jog 2 mm at 2 mm/s, direction chosen by the operator (+ / −), limit chain must be closed | step generator feedback + operator |
   | `spindle` | 300 rpm forward for 3 s, then off | speed from the spindle encoder (warning outside 50–150 %) + operator |

   If the script switched the machine on, it switches it off again at the end, also after `q`, Ctrl+C or an error.

Keys: `j`/`y` yes, `n` no, `s` skip, `q` quit. Operator actions fail after `--timeout` seconds (default 60).
Summary on screen and in `~/emco-selfcheck-<date>-<time>.log`; exit code 1 if any step failed.

## Signal summary (7I76EU → machine)

| 7I76EU | HAL | Machine |
|---|---|---|
| TB2 STEP0/DIR0 | stepgen.00 | X stepper board X201 CK X / DIR X (differential) |
| TB2 STEP1/DIR1 | stepgen.01 | Z X201 CK Z / DIR Z |
| TB2 STEP2/DIR2 | stepgen.02 (velocity mode) × belt scale (mux-belt, mult-spindle-clk) | main drive FRC CLK MD / DIR MD |
| TB3 ENCA+/IDX+ | encoder.00 (counter mode) | spindle encoder STROBE / SYNC |
| INPUT0 / 2 | joint.0/1.home-sw-in | X / Z reference switch |
| INPUT1 / 3 | x/z-sync-bero (unused) | sync Beros (NPN, pull-ups -R20/-R21) |
| INPUT4 | iocontrol.0.emc-enable-in | E-stop chain OK (K1/K2) – monitored only |
| INPUT5/6/7 | door-closed, gearcover-closed, estop-s1-aux | status |
| INPUT8/9 | emco-turret.0.strobe/sync | turret decoder via optocoupler -A11 |
| INPUT10/11 | drive-ni, drive-ia-md | main drive status via -A11 |
| INPUT12/13 | joint.0/1 pos/neg-lim-sw-in (via input-NN-not) | X / Z end-of-travel switches (NC chains) |
| OUTPUT8 (sourcing) | iocontrol.0.coolant-flood (M8/M9) | coolant pump relay -K10 |
| OUTPUT10 (sourcing) | screen button "Light" | 24 V LED strip -E1 (max. 400 mA) |
| TB3 ENCB+ | encoder.00 count direction | jumper from DIR2+ (spindle direction) |
| OUTPUT0 (sourcing) | emco-turret.0.fwd | turret relay (motor forward) |
| OUTPUT1 (sinking + pull-up) | drives-enable | E-Achse X201:16 |
| OUTPUT2/3 | fixed | SR X / SR Z |
| OUTPUT4/5 | spindle-on / inverted | E/AMD / E/AMD-NEG |
| OUTPUT6/7 | fixed | SR M / SR M-NEG |

## VERIFY before connecting anything

These came from 30-year-old drawings with undocumented signal semantics. Do them in order:

1. **Meter X201 (stepper board) and X1 (main drive) against a still-running original controller** if
   possible: direction and active level of SR X, SR Z, E-Achse, E/AMD, SR M, NI, IA MD; polarity of
   every CK/DIR/CLK pair; the X201 GND pin (not shown in the scans). Adjust `output-NN-invert` and the fixed
   `setp output-02/03/06/07` values in the HAL file.
2. **Bench test** the 7I76EU alone: ping, `--readhmid`, LinuxCNC starts, scope STEP/DIR pairs, toggle every
   output with `halcmd setp` and measure 0/5 V on the pull-up lines (sinking outputs only!).
3. **Inputs**: toggle every switch and Bero by hand and watch `halshow`. The Beros are NPN (original parts list:
   Balluff BES 516-343-E0-X NPN), so -R20/-R21 stay. Confirm the -A11 optocoupler is fast enough for STROBE.
4. **One axis at a time**, low speed, hand on E-stop: direction (`SCALE` sign), then `SCALE` (placeholder
   1000 steps/mm) with a dial indicator over ≥ 40 mm.
5. **Velocity/acceleration**: raise until a stall, back off 30 % — 5-phase steppers lose steps silently.
6. **Homing** direction and the soft limits (X −0.5..48, Z −228..0.5 are placeholders).
7. **Spindle**: `[SPINDLE_0]BELT1/2/3_SCALE` = CLK pulses per spindle revolution for each belt step (measure
   with a tachometer); encoder `ENCODER_SCALE` = STROBE pulses per revolution (negate if revs count down in M3);
   index once per rev; check that revs count down in M4.
8. **Turret**: scope STROBE/SYNC while indexing by hand to confirm the assumption in `emco_turret.comp`
   (one STROBE per station, SYNC at station 1), then `STATIONS`, `LOCK_TIME`, `TIMEOUT`.

The E-stop chain is hardwired (S1/S2/S3 → K1/K2) and must stay that way: LinuxCNC only reads it.

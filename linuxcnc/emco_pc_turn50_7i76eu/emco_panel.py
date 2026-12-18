#!/usr/bin/env python3
"""HAL userspace component for the EMCO X9B000 machine keyboard (Sinumerik 840D/810D style, USB 05bd:1379).

Loaded by emco_panel.hal:  loadusr -Wn emco-panel python3 emco_panel.py
Protocol: tools/emco_panel.md in the repository. Key layout and codes: branding/emco_panel_codes.svg.

The component talks to the panel over /dev/hidraw* (udev rule udev/60-emco-panel.rules gives the plugdev
group access), starts it, watches its 1 s heartbeat and reconnects when it is unplugged. Without a panel it
just keeps emco-panel.connected false, so the config runs the same with or without it.

Pins (prefix emco-panel.):
  connected            out bit    panel started and heartbeat seen in the last 3 s
  key.<name>           out bit    every key, true while pressed (raw, for your own nets)
  led.<name>           in  bit    key LED (the 49 machine keys); press-feedback lights it while pressed too
  press-feedback       in  bit    light a key's LED while it is pressed (default [EMCO_PANEL]PRESS_FEEDBACK)
  mode-pos             out s32    mode selector position 0..11 (0 = left stop)
  mode-name            -          see [EMCO_PANEL]MODE_<pos> in the INI; printed when it changes
  feed-pos             out s32    feed override knob position 0..22
  feed-override-counts out s32    percent of the knob position (0..120, capped by [DISPLAY]MAX_FEED_OVERRIDE)
  spindle-override-counts out s32 percent, changed by the spindle -, 100 % and + keys
  mode-manual/-auto/-mdi out bit  pulses when the selector is turned to a mode
  jog-speed            out float  units/min: [EMCO_PANEL]JOG_SPEED, while RAPID is held JOG_SPEED_RAPID
  jog-increment        out float  units, from an INC selector position
  axis.<x|z>.plus/minus, axis.<x|z>.inc-plus/inc-minus     out bit (teleop mode, after homing)
  joint.<0|1>.plus/minus, joint.<0|1>.inc-plus/inc-minus   out bit (joint mode, before homing)
  home-x, home-z, home-all            out bit pulses (REF mode: +/-X, +/-Z, reference point key)
  program-run/-pause/-resume/-stop/-step                   out bit pulses
  block-delete-on/-off, optional-stop-on/-off, flood-on/-off, spindle-forward, spindle-stop  pulses
  is-teleop, is-paused, block-delete-is-on, optional-stop-is-on, flood-is-on   in bit (from halui)

Key functions (all only via halui, so LinuxCNC's own interlocks apply):
  CYCLE START   resume when paused, else run the program (selector on AUTO)
  CYCLE STOP / FEED STOP   pause          FEED START   resume        RESET   abort (program stop)
  SBL           one block (program step)   SKIP   toggle block delete   OPT STOP   toggle optional stop
  +X -X +Z -Z   jog (JOG: continuous, INC: one increment, REF: home that axis); RAPID held = fast jog
  reference point key   home all (REF)    SPINDLE START/STOP   spindle forward/stop (manual mode)
  spindle -, 100 %, +   spindle override in 5 % steps     coolant key   toggle flood (M8/M9)
  The other keys (chuck, tailstock, door, turret, conveyor, AUX, DRY RUN, 1x, blanks, softkeys) only
  drive their key.<name> pins.
"""
import glob
import os
import select
import signal
import sys
import time

import hal  # noqa: E402  (LinuxCNC python module)

VID_PID = "05BD:1379"
HEARTBEAT_TIMEOUT = 3.0
SEND_GAP = 0.006                 # s between two commands to the panel
PULSE = 0.15                     # halui samples its inputs every few ms; keep pulses clearly visible

# key code -> pin name (layout: tools/emco_panel.md)
KEYS = {
    0x3A: "sk-m", 0x39: "sk-recall", 0x7F: "f1", 0x7E: "f2", 0x78: "f3", 0x7D: "f4", 0x79: "f5", 0x7A: "f6",
    0x7B: "f7", 0x7C: "f8", 0x38: "sk-etc", 0x3C: "sk-select",
    0x80: "skip", 0x81: "dry-run", 0x88: "one-x", 0x89: "opt-stop", 0x90: "reset", 0x91: "sbl",
    0x98: "blank-98", 0x99: "blank-99",
    0x83: "blank-83", 0x84: "x-plus", 0x85: "c-plus", 0x8B: "z-minus", 0x8C: "rapid", 0x8D: "z-plus",
    0x93: "c-minus", 0x94: "x-minus", 0x95: "blank-95", 0x9B: "blank-9b", 0x9C: "ref-point", 0x9D: "blank-9d",
    0x86: "blank-86", 0x87: "blank-87", 0xA8: "blank-a8", 0x8E: "spindle-minus", 0x8F: "spindle-100",
    0xAC: "spindle-plus", 0x9E: "blank-9e", 0x9F: "blank-9f", 0xB4: "blank-b4",
    0xA9: "chuck-open", 0xAA: "chuck-close", 0xAB: "conveyor", 0xAD: "blank-ad", 0xAE: "turret",
    0xAF: "blank-af", 0xB1: "tail-back", 0xB2: "tail-fwd", 0xB3: "door", 0xB5: "coolant", 0xB6: "blank-b6",
    0xB7: "blank-b7",
    0xA0: "cycle-stop", 0xA1: "cycle-start", 0xA3: "feed-stop", 0xA5: "feed-start", 0xA6: "spindle-stop",
    0xB8: "spindle-start", 0xB9: "aux-off", 0xBB: "aux-on",
}
LED_KEYS = {code: name for code, name in KEYS.items() if code >= 0x80}      # softkeys have no LED
FEED_STEPS = [0, 1, 2, 4, 6, 8, 10, 20, 30, 40, 50, 60, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120]
DEFAULT_MODES = ["ref", "jog", "edit", "auto", "mdi", "teach",
                 "inc:0.001", "inc:0.01", "inc:0.1", "inc:1", "inc:10", "handwheel"]


def log(msg):
    print("emco-panel: " + msg, file=sys.stderr, flush=True)


class Ini:
    def __init__(self):
        self.ini = None
        path = os.environ.get("INI_FILE_NAME")
        if path:
            try:
                import linuxcnc
                self.ini = linuxcnc.ini(path)
            except Exception as e:                      # running under halrun without an INI is fine
                log("INI not readable (%s), using defaults" % e)

    def get(self, sec, key, default):
        v = self.ini.find(sec, key) if self.ini else None
        return default if v is None else v


class Panel:
    """hidraw link: frames [cmd, a, b, (cmd+a+b) % 253] in 8-byte reports."""

    def __init__(self):
        self.fd = None
        self.last_send = 0.0

    @staticmethod
    def find():
        for h in glob.glob("/sys/class/hidraw/hidraw*"):
            if VID_PID in os.path.realpath(os.path.join(h, "device")).upper():
                return "/dev/" + os.path.basename(h)
        return None

    def open(self):
        dev = self.find()
        if not dev:
            return False
        try:
            self.fd = os.open(dev, os.O_RDWR | os.O_NONBLOCK)
        except OSError as e:
            log("cannot open %s: %s (udev rule 60-emco-panel.rules installed? user in plugdev?)" % (dev, e))
            return False
        self.send(1, 0, 0)                               # start: version, switch positions, heartbeat
        log("panel on %s" % dev)
        return True

    def close(self):
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
        self.fd = None

    def send(self, cmd, a, b):
        """one command; the panel drops commands that follow each other faster than a few ms"""
        assert self.fd is not None
        wait = self.last_send + SEND_GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        os.write(self.fd, b"\x00" + bytes([cmd, a, b, (cmd + a + b) % 253, 0, 0, 0, 0]))
        self.last_send = time.time()

    def read(self, timeout):
        assert self.fd is not None
        r, _, _ = select.select([self.fd], [], [], timeout)
        out = []
        while r:
            try:
                d = os.read(self.fd, 64)
            except BlockingIOError:
                break
            if len(d) >= 4 and (d[0] + d[1] + d[2]) % 253 == d[3]:
                out.append((d[0], d[1], d[2]))
            r, _, _ = select.select([self.fd], [], [], 0)
        return out


class Component:
    def __init__(self):
        ini = Ini()
        self.modes = [ini.get("EMCO_PANEL", "MODE_%d" % i, DEFAULT_MODES[i]).strip().lower() for i in range(12)]
        vel = float(ini.get("DISPLAY", "DEFAULT_LINEAR_VELOCITY", 5)) * 60
        vmax = float(ini.get("DISPLAY", "MAX_LINEAR_VELOCITY", 12.5)) * 60
        self.jog_speed = float(ini.get("EMCO_PANEL", "JOG_SPEED", vel))
        self.jog_rapid = float(ini.get("EMCO_PANEL", "JOG_SPEED_RAPID", vmax))
        self.feed_max = int(round(float(ini.get("DISPLAY", "MAX_FEED_OVERRIDE", 1.2)) * 100))
        self.sp_min = int(round(float(ini.get("DISPLAY", "MIN_SPINDLE_0_OVERRIDE", 0.5)) * 100))
        self.sp_max = int(round(float(ini.get("DISPLAY", "MAX_SPINDLE_0_OVERRIDE", 1.0)) * 100))
        self.sp_step = int(ini.get("EMCO_PANEL", "SPINDLE_OVERRIDE_STEP", 5))
        feedback = str(ini.get("EMCO_PANEL", "PRESS_FEEDBACK", "1")).strip().lower() in ("1", "true", "yes")

        h = self.h = hal.component("emco-panel")
        P = lambda n, t=hal.HAL_BIT, d=hal.HAL_OUT: h.newpin(n, t, d)
        P("connected")
        for name in KEYS.values():
            P("key." + name)
        for name in LED_KEYS.values():
            P("led." + name, d=hal.HAL_IN)
        P("press-feedback", d=hal.HAL_IN)
        P("mode-pos", hal.HAL_S32)
        P("feed-pos", hal.HAL_S32)
        P("feed-override-counts", hal.HAL_S32)
        P("spindle-override-counts", hal.HAL_S32)
        P("jog-speed", hal.HAL_FLOAT)
        P("jog-increment", hal.HAL_FLOAT)
        self.pulses = ["mode-manual", "mode-auto", "mode-mdi", "home-x", "home-z", "home-all",
                       "program-run", "program-pause", "program-resume", "program-stop", "program-step",
                       "block-delete-on", "block-delete-off", "optional-stop-on", "optional-stop-off",
                       "flood-on", "flood-off", "spindle-forward", "spindle-stop",
                       "axis.x.inc-plus", "axis.x.inc-minus", "axis.z.inc-plus", "axis.z.inc-minus",
                       "joint.0.inc-plus", "joint.0.inc-minus", "joint.1.inc-plus", "joint.1.inc-minus"]
        for n in self.pulses:
            P(n)
        for n in ("axis.x.plus", "axis.x.minus", "axis.z.plus", "axis.z.minus",
                  "joint.0.plus", "joint.0.minus", "joint.1.plus", "joint.1.minus"):
            P(n)
        for n in ("is-teleop", "is-paused", "block-delete-is-on", "optional-stop-is-on", "flood-is-on"):
            P(n, d=hal.HAL_IN)
        h.ready()
        h["press-feedback"] = feedback
        h["jog-speed"] = self.jog_speed
        h["spindle-override-counts"] = 100 if self.sp_min <= 100 <= self.sp_max else self.sp_max
        self.pulse_until = {}
        self.pressed = set()
        self.leds_sent = {}
        self.mode = None
        self.panel = Panel()
        self.last_seen = 0.0
        self.next_try = 0.0

    # ------------------------------------------------------------ helpers
    def pulse(self, name):
        self.h[name] = True
        self.pulse_until[name] = time.time() + PULSE

    def mode_kind(self):
        m = self.modes[self.mode] if self.mode is not None and 0 <= self.mode < 12 else ""
        return m.split(":")[0], m

    def release_all(self):
        """panel gone or stopped: no key may stay 'pressed' (a held jog key would keep jogging)"""
        for name in KEYS.values():
            self.h["key." + name] = False
        self.pressed.clear()
        self.update_jog()
        self.h["connected"] = False

    # ------------------------------------------------------------ panel events
    def on_mode(self, pos):
        self.mode = pos
        self.h["mode-pos"] = pos
        kind, full = self.mode_kind()
        log("mode selector %d = %s" % (pos, full or "?"))
        if kind in ("jog", "inc", "ref"):
            self.pulse("mode-manual")
        elif kind == "auto":
            self.pulse("mode-auto")
        elif kind == "mdi":
            self.pulse("mode-mdi")
        if kind == "inc":
            try:
                self.h["jog-increment"] = float(full.split(":", 1)[1])
            except (IndexError, ValueError):
                log("bad increment in MODE_%d = %s" % (pos, full))
        self.update_jog()

    def on_feed(self, pos):
        self.h["feed-pos"] = pos
        pct = FEED_STEPS[pos] if 0 <= pos < len(FEED_STEPS) else 100
        self.h["feed-override-counts"] = min(pct, self.feed_max)

    def on_key(self, code, down):
        name = KEYS.get(code)
        if name is None:
            log("unknown key code %02x" % code)
            return
        self.h["key." + name] = down
        if down:
            self.pressed.add(name)
        else:
            self.pressed.discard(name)
        kind, _ = self.mode_kind()
        if name in ("x-plus", "x-minus", "z-plus", "z-minus", "rapid"):
            if down and kind == "inc" and name != "rapid":
                ax, sign = name.split("-")
                if self.h["is-teleop"]:
                    self.pulse("axis.%s.inc-%s" % (ax, sign))
                else:
                    self.pulse("joint.%d.inc-%s" % (0 if ax == "x" else 1, sign))
            elif down and kind == "ref" and name != "rapid":
                self.pulse("home-x" if name.startswith("x") else "home-z")
            self.update_jog()
            return
        if not down:
            return
        h = self.h
        if name == "cycle-start":
            if h["is-paused"]:
                self.pulse("program-resume")
            elif kind == "auto":
                self.pulse("program-run")
        elif name in ("cycle-stop", "feed-stop"):
            self.pulse("program-pause")
        elif name == "feed-start":
            self.pulse("program-resume")
        elif name == "reset":
            self.pulse("program-stop")
        elif name == "sbl":
            self.pulse("program-step")
        elif name == "skip":
            self.pulse("block-delete-off" if h["block-delete-is-on"] else "block-delete-on")
        elif name == "opt-stop":
            self.pulse("optional-stop-off" if h["optional-stop-is-on"] else "optional-stop-on")
        elif name == "coolant":
            self.pulse("flood-off" if h["flood-is-on"] else "flood-on")
        elif name == "ref-point" and kind == "ref":
            self.pulse("home-all")
        elif name == "spindle-start":
            self.pulse("spindle-forward")
        elif name == "spindle-stop":
            self.pulse("spindle-stop")
        elif name in ("spindle-minus", "spindle-plus", "spindle-100"):
            c = h["spindle-override-counts"]
            c = 100 if name == "spindle-100" else c + (self.sp_step if name == "spindle-plus" else -self.sp_step)
            h["spindle-override-counts"] = max(self.sp_min, min(self.sp_max, c))

    def update_jog(self):
        """continuous jog pins follow the held keys, only in JOG mode"""
        kind, _ = self.mode_kind()
        h = self.h
        h["jog-speed"] = self.jog_rapid if "rapid" in self.pressed else self.jog_speed
        jog = kind == "jog" and h["connected"]
        teleop = h["is-teleop"]
        for ax, joint in (("x", 0), ("z", 1)):
            for sign in ("plus", "minus"):
                held = jog and ("%s-%s" % (ax, sign)) in self.pressed
                h["axis.%s.%s" % (ax, sign)] = held and teleop
                h["joint.%d.%s" % (joint, sign)] = held and not teleop

    def update_leds(self, force=False):
        h = self.h
        for code, name in LED_KEYS.items():
            on = bool(h["led." + name]) or (bool(h["press-feedback"]) and name in self.pressed)
            if force or self.leds_sent.get(code) != on:
                self.panel.send(2, code, 0x11 if on else 0x10)
                self.leds_sent[code] = on

    # ------------------------------------------------------------ main loop
    def run(self):
        teleop_was = None
        while True:
            now = time.time()
            for name, until in list(self.pulse_until.items()):
                if now >= until:
                    self.h[name] = False
                    del self.pulse_until[name]
            if self.panel.fd is None:
                if now >= self.next_try:
                    self.next_try = now + 1.0
                    if self.panel.open():
                        self.last_seen = now
                        self.leds_sent.clear()
                time.sleep(0.05)
                continue
            try:
                for t, a, b in self.panel.read(0.02):
                    self.last_seen = time.time()
                    if not self.h["connected"]:
                        self.h["connected"] = True
                        self.update_leds(force=True)
                    if t == 0x64:
                        if b in (0x10, 0x11):
                            self.on_key(a, b == 0x11)
                        elif b == 0x41:
                            self.on_mode(a)
                        elif b == 0x81:
                            self.on_feed(a)
                    elif t == 0x67:
                        log("panel reports error %02x" % a)
                if self.h["is-teleop"] != teleop_was:      # homing finished: move held jog to axis pins
                    teleop_was = self.h["is-teleop"]
                    self.update_jog()
                if self.h["connected"]:
                    self.update_leds()
                if time.time() - self.last_seen > HEARTBEAT_TIMEOUT:
                    raise OSError("no heartbeat for %.0f s" % HEARTBEAT_TIMEOUT)
            except OSError as e:
                log("panel lost (%s), reconnecting" % e)
                self.panel.close()
                self.release_all()

    def shutdown(self):
        self.release_all()
        if self.panel.fd is not None:
            try:
                for code in LED_KEYS:
                    self.panel.send(2, code, 0x10)
                self.panel.send(0, 0, 0)                 # stop: panel goes quiet
            except OSError:
                pass
            self.panel.close()


def main():
    comp = Component()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        comp.run()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        comp.shutdown()


if __name__ == "__main__":
    main()

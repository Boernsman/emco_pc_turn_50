#!/usr/bin/env python3
"""Long-running search for the start sequence of the EMCO X9A000 machine keyboard (serial version).

The X9A000 is the RS-232/RS-485 predecessor of the USB X9B000 (emco_keyboards/PROTOCOL.md). Like the USB panel
it sends nothing until the PC has started it, and nothing about its protocol is published. This tool
sends candidate commands over a serial port (an RS-485 or RS-232 USB adapter) and stops at the first
answer, logging the commands that came before it - the same approach that found the USB panel's start
command (emco_keyboards/tools/emco_panel_probe.py).

Search order: line settings by likelihood (9600 7E1 first: the only setting reported from a WinNC
capture), and for each of them
  smart    ASCII words, control characters, the USB panel's frames (raw and with FD/FE/FF markers)
  single   every byte value (0..127 with 7 data bits)
  pair     every two-byte combination
then, for 9600 7E1 only, every three-byte combination (about 2.5 days in all at ~15 commands/s). Everything is enumerated
deterministically, so the run resumes where it stopped (state in ~/emco_panel_probe/x9a_state.json).

Before starting: panel powered, knobs away from their left stop, if possible one key taped down, so a
panel that only reports changes still has something to report once it is started.

    python3 emco_keyboards/tools/emco_x9a_probe.py --port /dev/ttyUSB0            # start or resume
    python3 emco_keyboards/tools/emco_x9a_probe.py --status                       # progress and ETA
    python3 emco_keyboards/tools/emco_x9a_probe.py --restart                      # forget the position
    systemd-run --user --unit=emco-x9a python3 emco_keyboards/tools/emco_x9a_probe.py --port /dev/ttyUSB0

Only bytes on the serial data lines are sent; DTR and RTS are held on (the RS-232 side of the panel
echoes DTR as DSR). An RS-485 adapter with automatic direction switching is assumed. A lone 00 byte
right after sending is treated as a line artifact (seen with one RS-485 polarity) and only counted.
"""
import argparse
import collections
import json
import os
import signal
import sys
import time

import serial

STATE_DIR = os.path.expanduser("~/emco_panel_probe")
STATE = os.path.join(STATE_DIR, "x9a_state.json")
LOG = os.path.join(STATE_DIR, "x9a_probe.log")
HISTORY = 48
WINDOW = 0.06                    # s to listen after each command

# line settings, most likely first
SETTINGS = [(9600, "7E1"), (9600, "8N1"), (9600, "8E1"), (19200, "7E1"), (19200, "8N1"), (19200, "8E1"),
            (4800, "7E1"), (4800, "8N1"), (2400, "7E1"), (2400, "8N1"), (1200, "7E1"), (1200, "8N1"),
            (38400, "8N1"), (57600, "8N1"), (115200, "8N1"), (9600, "7O1"), (9600, "8O1")]
TRI_SETTINGS = 1                 # three-byte search only for 9600 7E1 (2.1 M commands, ~39 h)
FORMATS = {"7E1": (7, "E", 1), "7O1": (7, "O", 1), "8N1": (8, "N", 1), "8E1": (8, "E", 1), "8O1": (8, "O", 1)}


def smart_list(bits):
    words = ["INIT", "init", "START", "RESET", "EMCO", "ON", "RUN", "GO", "ID", "VER", "V", "?", "S", "R",
             "I", "K", "KEY", "KB", "TAST", "WINNC", "HELLO", "ENABLE", "POLL", "SCAN", "LED", "AT", "ATZ",
             "ATI", "OK", "ACK", "*IDN?", "%", "M", "T", "P", "Q"]
    out = []
    for w in words:
        for end in ("", "\r", "\n", "\r\n"):
            out.append((w + end).encode())
    for c in range(32):                                   # control characters alone and doubled
        out.append(bytes([c]))
        out.append(bytes([c, c]))
    for c in (0x02, 0x01):                                # STX/SOH framed short commands
        for k in range(0x20, 0x7F):
            out.append(bytes([c, k, 0x03]))
    core = bytes([1, 0, 0, 1])                            # USB panel start frame, raw and framed
    for f in (core, b"\xfe" + core, b"\xff" + core, b"\xfd" + core, core + b"\xff", core + b"\xfe",
              b"\xfe" + core + b"\xff", b"\xff" + core + b"\xfe", b"\xfd" + core + b"\xfe"):
        out.append(f)
    top = 0x80 if bits == 7 else 0x100
    seen, uniq = set(), []
    for b in out:
        if all(x < top for x in b) and b not in seen:
            seen.add(b)
            uniq.append(b)
    return uniq


def phases_for(i):
    bits = FORMATS[SETTINGS[i][1]][0]
    top = 1 << bits
    smart = smart_list(bits)
    ph = [("smart", len(smart), lambda n, s=smart: s[n]),
          ("single", top, lambda n: bytes([n])),
          ("pair", top * top, lambda n, t=top: bytes([n % t, n // t]))]
    if i < TRI_SETTINGS:
        ph.append(("tri", top ** 3, lambda n, t=top: bytes([n % t, (n // t) % t, n // (t * t)])))
    return ph


PLAN = []                                                  # (setting index, phase name, size, fn)
for _i in range(len(SETTINGS)):
    for _name, _size, _fn in phases_for(_i):
        PLAN.append((_i, _name, _size, _fn))
TOTAL = sum(p[2] for p in PLAN)


def candidate(idx):
    for i, name, size, fn in PLAN:
        if idx < size:
            return i, name, fn(idx)
        idx -= size
    raise IndexError("past the end")


def plan_start(i_setting, phase):
    pos = 0
    for i, name, size, _ in PLAN:
        if i == i_setting and name == phase:
            return pos
        pos += size
    raise KeyError(phase)


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def load_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"next": 0, "sent": 0, "artifacts": 0}


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f)
    os.replace(tmp, STATE)


def status(st):
    idx = min(st["next"], TOTAL - 1)
    i, name, cmd = candidate(idx)
    baud, fmt = SETTINGS[i]
    rate = st.get("rate") or 0
    print("position  %d of %d (%.3f %%): %d %s, phase %s, next %s"
          % (st["next"], TOTAL, 100.0 * st["next"] / TOTAL, baud, fmt, name, cmd.hex(" ")))
    print("sent      %d commands, %d lone-00 artifacts, rate %.1f/s" % (st["sent"], st.get("artifacts", 0), rate))
    if rate:
        pos = 0
        for j, n, size, _ in PLAN:
            if st["next"] < pos + size:
                print("  %6d %s %-6s done in %.1f h" % (SETTINGS[j][0], SETTINGS[j][1], n,
                                                       (pos + size - max(st["next"], pos)) / rate / 3600))
            pos += size
    if os.path.exists(LOG):
        hits = [l.strip() for l in open(LOG) if " HIT " in l]
        print("hits in log: %d%s" % (len(hits), "" if not hits else ", last: " + hits[-1]))


def open_port(port, i):
    baud, fmt = SETTINGS[i]
    bits, par, stop = FORMATS[fmt]
    s = serial.Serial(port, baud, bytesize=bits, parity=par, stopbits=stop, timeout=0)
    s.dtr = True
    s.rts = True
    s.reset_input_buffer()
    return s


def run(args):
    os.makedirs(STATE_DIR, exist_ok=True)
    st = load_state()
    if args.restart:
        st = {"next": 0, "sent": 0, "artifacts": 0}
    if args.start is not None:
        st["next"] = args.start
    stop = {"now": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(now=True))
    signal.signal(signal.SIGINT, lambda *_: stop.update(now=True))
    recent = collections.deque(maxlen=HISTORY)
    cur_setting, s = None, None
    t_rate, n_rate, last_save, last_status = time.time(), 0, time.time(), time.time()
    log("start on %s at position %d of %d" % (args.port, st["next"], TOTAL))
    hit = None
    while not stop["now"] and st["next"] < TOTAL:
        i, name, cmd = candidate(st["next"])
        if i != cur_setting:
            if s:
                s.close()
            s = open_port(args.port, i)
            cur_setting = i
            log("line setting %d %s" % SETTINGS[i])
            recent.clear()
        assert s is not None
        s.write(cmd)
        s.flush()
        time.sleep(len(cmd) * 11.0 / SETTINGS[i][0])      # until the bytes are on the line
        recent.append(cmd)
        end, data = time.time() + args.window, b""
        while time.time() < end:
            data += s.read(256)
            if not data:
                time.sleep(0.002)
        st["next"] += 1
        st["sent"] += 1
        n_rate += 1
        if data == b"\x00":
            st["artifacts"] = st.get("artifacts", 0) + 1
        elif data:
            hit = data
            log("HIT %d %s phase %s: got %s; commands before it (oldest first):\n    %s"
                % (SETTINGS[i][0], SETTINGS[i][1], name, data.hex(" "),
                   "\n    ".join(c.hex(" ") for c in recent)))
            log("HIT listening %d s for more - press keys / turn knobs now if you are there" % args.after_hit)
            end = time.time() + args.after_hit
            while time.time() < end:
                more = s.read(256)
                if more:
                    log("HIT more %s" % more.hex(" "))
                else:
                    time.sleep(0.01)
            break
        now = time.time()
        if now - last_save > 30:
            st["rate"] = round(n_rate / (now - t_rate), 2)
            save_state(st)
            last_save = now
        if now - last_status > 600:
            log("progress %d/%d (%d %s %s), %.1f cmd/s, %d artifacts"
                % (st["next"], TOTAL, SETTINGS[i][0], SETTINGS[i][1], name, st.get("rate", 0), st.get("artifacts", 0)))
            last_status, t_rate, n_rate = now, now, 0
    if s:
        s.close()
    save_state(st)
    if hit is not None:
        log("stopped after HIT at position %d; --start N continues past it" % st["next"])
        return 2
    log("stopped at position %d%s" % (st["next"], " (search space done)" if st["next"] >= TOTAL else ""))
    return 0


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--port", default="/dev/ttyUSB0")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--restart", action="store_true")
    ap.add_argument("--start", type=int, help="continue at this candidate index")
    ap.add_argument("--window", type=float, default=WINDOW, help="listen time per command, s")
    ap.add_argument("--after-hit", type=float, default=120)
    a = ap.parse_args()
    if a.status:
        status(load_state())
        return 0
    return run(a)


if __name__ == "__main__":
    sys.exit(main())

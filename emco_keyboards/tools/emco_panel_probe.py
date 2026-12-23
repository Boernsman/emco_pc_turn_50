#!/usr/bin/env python3
"""Long-running search for the command that wakes up the EMCO X9B000 machine keyboard.

The panel (USB 05bd:1379, "Rafi GmbH & Co. KG / EMCO Maschinentastatur") is a vendor-defined
HID device: 8-byte output reports in, 8-byte input reports out, interrupt IN every 10 ms. Without
WinNC's start sequence it sends nothing, so this script sends candidate output reports and
watches for any reaction:

  HIT      any input report from the panel -> the run stops, see the log for the commands before it
  SLOW     an output report that took much longer than usual to be accepted (firmware did work)
  REJECT   an output report the panel refused (stall) while the others were accepted
  GONE     the panel vanished from USB (reset, bootloader?) -> waits for it, logs, stops

Search order (each phase is enumerated deterministically, so the run can resume anywhere):
  smart   ASCII words, STX/ETX framed bytes, length-prefixed commands, escape sequences  (~4 k)
  pair01  every value of bytes 0 and 1, rest 0                                           (65 536)
  pairs   every value of every other pair of byte positions, rest 0                      (1.8 M)
  tri012  every value of bytes 0, 1 and 2, rest 0                                        (16.8 M)
At ~30 ms per command: smart + pair01 ~35 min, pairs ~15 h, tri012 ~6 days.

Before starting, put the panel into a state that differs from "all zero": leave the feed-override
knob away from 0 % and, if you can, tape one key down. A panel that only reports changes then
still answers when it gets enabled, so the run needs nobody at the machine.

    python3 emco_keyboards/tools/emco_panel_probe.py                 # start or resume (state in ~/emco_panel_probe/)
    python3 emco_keyboards/tools/emco_panel_probe.py --status        # progress, rate, ETA, events so far
    python3 emco_keyboards/tools/emco_panel_probe.py --restart       # forget the saved position
    systemd-run --user --unit=emco-probe python3 ~/emco_pc_turn_50/tools/emco_panel_probe.py
                                                      # run detached; journalctl --user -u emco-probe

Needs read/write access to the panel's hidraw node (udev rule 60-emco-panel.rules, group plugdev).
Risk: unknown commands could in principle change settings in the panel's firmware. The script only
sends HID output reports (what WinNC sends too), never vendor or firmware-update requests.
"""
import argparse
import collections
import errno
import glob
import json
import os
import select
import signal
import statistics
import sys
import time

VID_PID = "05BD:1379"
STATE_DIR = os.path.expanduser("~/emco_panel_probe")
STATE = os.path.join(STATE_DIR, "state.json")
LOG = os.path.join(STATE_DIR, "probe.log")
HISTORY = 64              # commands kept for the log when something happens


# ---------------------------------------------------------------- candidate phases
def pad(b):
    return bytes(b[:8]).ljust(8, b"\x00")


def smart_list():
    words = [b"INIT", b"init", b"START", b"start", b"RESET", b"reset", b"EMCO", b"emco", b"ON",
             b"on", b"RUN", b"GO", b"ID", b"VER", b"V", b"?", b"S", b"R", b"I", b"K", b"KEY",
             b"KB", b"TAST", b"WINNC", b"WinNC", b"HELLO", b"ENABLE", b"POLL", b"SCAN", b"LED",
             b"\r", b"\n", b"\r\n", b"AT", b"ATZ", b"ATI", b"OK", b"ACK", b"SYN", b"*IDN?"]
    out = [pad(w) for w in words]
    for c in range(256):
        out.append(pad([0x02, c, 0x03]))                 # STX c ETX
        out.append(pad([0x02, c, 0x03, c ^ 0x02 ^ 0x03]))  # with XOR checksum
        out.append(pad([0x1B, c]))                       # ESC c
        out.append(pad([0x01, c]))                       # SOH c
        out.append(pad([0x05, c]))                       # ENQ c
        out.append(pad([0x06, c]))                       # ACK c
        out.append(pad([0xAA, 0x55, c]))                 # sync word + c
        out.append(pad([0x55, 0xAA, c]))
        out.append(pad([0xFF, c]))
        out.append(pad([c, 0xFF]))
        out.append(pad([8, c]))                          # length-prefixed
        out.append(pad([c] + [0xFF] * 7))
        out.append(pad([c, c ^ 0xFF]))                   # command + complement
        out.append(pad([c, 0, 0, 0, 0, 0, 0, c]))        # command + trailing copy (checksum)
        out.append(pad([c, 0, 0, 0, 0, 0, 0, (-c) & 0xFF]))
        out.append(pad([c] * 8))
    seen, uniq = set(), []
    for b in out:
        if b not in seen:
            seen.add(b)
            uniq.append(b)
    return uniq


SMART = smart_list()
PAIRS = [(i, j) for i in range(8) for j in range(i + 1, 8) if (i, j) != (0, 1)]


def phase_smart(n):
    return SMART[n]


def phase_pair01(n):
    return pad([n & 0xFF, n >> 8])


def phase_pairs(n):
    i, j = PAIRS[n >> 16]
    b = [0] * 8
    b[i], b[j] = n & 0xFF, (n >> 8) & 0xFF
    return bytes(b)


def phase_tri012(n):
    return pad([n & 0xFF, (n >> 8) & 0xFF, n >> 16])


PHASES = [("smart", len(SMART), phase_smart),
          ("pair01", 1 << 16, phase_pair01),
          ("pairs", len(PAIRS) << 16, phase_pairs),
          ("tri012", 1 << 24, phase_tri012)]
TOTAL = sum(p[1] for p in PHASES)


def candidate(idx):
    for name, size, fn in PHASES:
        if idx < size:
            return name, fn(idx)
        idx -= size
    raise IndexError("candidate index past the end")


# ---------------------------------------------------------------- device and state
def find_panel():
    for h in glob.glob("/sys/class/hidraw/hidraw*"):
        if VID_PID in os.path.realpath(os.path.join(h, "device")).upper():
            return "/dev/" + os.path.basename(h)
    return None


def load_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"next": 0, "sent": 0, "events": 0, "started": time.time()}


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f)
    os.replace(tmp, STATE)


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def fmt_eta(sec):
    d, rem = divmod(int(sec), 86400)
    return "%dd %02dh%02dm" % (d, rem // 3600, rem % 3600 // 60)


def status(st):
    idx = st["next"]
    name, cmd = candidate(min(idx, TOTAL - 1))
    rate = st.get("rate", 0)
    print("position  %d of %d (%.3f %%), phase %s, next %s"
          % (idx, TOTAL, 100.0 * idx / TOTAL, name, cmd.hex(" ")))
    print("sent      %d commands, %d events" % (st["sent"], st["events"]))
    if rate:
        print("rate      %.1f commands/s" % rate)
        start = 0
        for pname, size, _ in PHASES:
            end = start + size
            if idx < end:
                print("  %-7s done in %s" % (pname, fmt_eta((end - idx) / rate)))
            start = end
    if os.path.exists(LOG):
        ev = [l for l in open(LOG) if any(k in l for k in ("HIT", "SLOW", "REJECT", "GONE"))]
        print("events in log: %d%s" % (len(ev), "" if not ev else ", last: " + ev[-1].strip()))


# ---------------------------------------------------------------- main loop
def run(args):
    os.makedirs(STATE_DIR, exist_ok=True)
    st = load_state()
    if args.restart:
        st = {"next": 0, "sent": 0, "events": 0, "started": time.time()}
    if args.start is not None:
        st["next"] = args.start
    dev = find_panel()
    if not dev:
        sys.exit("EMCO panel %s not found" % VID_PID)
    fd = os.open(dev, os.O_RDWR | os.O_NONBLOCK)
    log("start on %s at position %d of %d (window %.0f ms)" % (dev, st["next"], TOTAL, args.window * 1e3))

    stop = {"now": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(now=True))
    signal.signal(signal.SIGINT, lambda *_: stop.update(now=True))

    recent = collections.deque(maxlen=HISTORY)
    durations = collections.deque(maxlen=2000)
    rejected_before = 0
    t_rate, n_rate = time.time(), 0
    last_save = last_status = time.time()
    hit = False

    def history():
        return "\n    " + "\n    ".join("%-7s %s" % (n, c.hex(" ")) for n, c in recent)

    def listen(window):
        nonlocal hit
        end = time.perf_counter() + window
        while True:
            left = end - time.perf_counter()
            if left <= 0:
                return
            r, _, _ = select.select([fd], [], [], left)
            if r:
                try:
                    data = os.read(fd, 64)
                except BlockingIOError:
                    continue
                if not hit:
                    log("HIT input report %s; commands before it (oldest first):%s"
                        % (data.hex(" "), history()))
                else:
                    log("HIT more input %s" % data.hex(" "))
                hit = True

    while not stop["now"] and st["next"] < TOTAL:
        name, cmd = candidate(st["next"])
        t = time.perf_counter()
        try:
            os.write(fd, b"\x00" + cmd)          # report ID 0 + 8 bytes
            ok = True
        except OSError as e:
            ok = False
            if e.errno in (errno.ENODEV, errno.ENOENT, errno.EIO, errno.ESHUTDOWN):
                recent.append((name, cmd))
                log("GONE panel disappeared after %s %s (%s); commands before it:%s"
                    % (name, cmd.hex(" "), e, history()))
                st["events"] += 1
                st["next"] += 1
                save_state(st)
                for _ in range(120):            # wait up to 2 min for it to come back
                    time.sleep(1)
                    if find_panel():
                        log("GONE panel is back as %s; stopping so the event can be looked at" % find_panel())
                        break
                else:
                    log("GONE panel did not come back within 2 min")
                return 3
            rejected_before += 1
            log("REJECT %s %s: %s" % (name, cmd.hex(" "), e))
            st["events"] += 1
        dt = time.perf_counter() - t
        recent.append((name, cmd))
        if ok:
            if len(durations) >= 500:
                med = statistics.median(durations)
                if dt > max(10 * med, 0.020):
                    log("SLOW %s %s took %.1f ms (median %.2f ms)" % (name, cmd.hex(" "), dt * 1e3, med * 1e3))
                    st["events"] += 1
            durations.append(dt)
        listen(args.window)
        st["next"] += 1
        st["sent"] += 1
        n_rate += 1

        if hit:
            log("HIT listening %d s for more reports - turn the knobs / press keys now if you are there"
                % args.after_hit)
            listen(args.after_hit)
            break
        now = time.time()
        if now - last_save > 30:
            st["rate"] = n_rate / (now - t_rate)
            save_state(st)
            last_save = now
        if now - last_status > 600:
            log("progress %d/%d phase %s cmd %s, %.1f cmd/s, %d events"
                % (st["next"], TOTAL, name, cmd.hex(" "), st.get("rate", 0), st["events"]))
            last_status = now
            t_rate, n_rate = now, 0

    try:
        os.write(fd, b"\x00" * 9)
    except OSError:
        pass
    os.close(fd)
    save_state(st)
    if hit:
        st["events"] += 1
        save_state(st)
        log("stopped after HIT at position %d; restart with --start N to continue past it" % st["next"])
        return 2
    log("stopped at position %d%s" % (st["next"], " (search space done)" if st["next"] >= TOTAL else ""))
    return 0


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--status", action="store_true", help="show progress and exit")
    ap.add_argument("--restart", action="store_true", help="start again from the first candidate")
    ap.add_argument("--start", type=int, help="continue from this candidate index")
    ap.add_argument("--window", type=float, default=0.025, help="listen time per command in s (default 0.025)")
    ap.add_argument("--after-hit", type=float, default=120, help="keep listening after a hit, s (default 120)")
    args = ap.parse_args()
    if args.status:
        status(load_state())
        return 0
    return run(args)


if __name__ == "__main__":
    sys.exit(main())

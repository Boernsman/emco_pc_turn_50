#!/usr/bin/env python3
"""X9A000 on RS-485: send WinNC's init/diag telegrams in the line formats an 80C196 bus may use and log
every answer. Bus telegram (from WinNC's RS-485 trace): [L][Z][Q][code...][ck], keyboard Z=0x20, PC Q=0xFA.
Line variants per baud rate:
  8N1      plain bytes
  9b-first first byte with 9th bit set (mark parity), rest 9th bit clear (space parity)
  9b-addr  extra address byte 0x20 with 9th bit set, then the telegram with 9th bit clear
  mark     all bytes with 9th bit set
  space    all bytes with 9th bit clear
Baud rates: standard ones plus 16 MHz 80C196 divisors (XTAL/(64*(B+1))).

    python3 emco_keyboards/tools/emco_x9a_rs485.py /dev/ttyUSB0

Parity is switched between writes, which itself puts a glitch byte on the line (00/F8/FE/FF): a "HIT" in the
9b-first / 9b-addr variants is only real if it looks like a telegram ([L] FA 20 ...). See emco_keyboards/PROTOCOL.md."""
import serial, sys, time, termios

port = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyUSB0"
INIT = bytes.fromhex("0620FA49FA63")
DIAG = bytes.fromhex("0620FA44FA5E")
BAUDS = [9600, 9615, 19200, 19231, 38400, 57600, 62500, 115200, 125000, 250000,
         83333, 50000, 41667, 31250, 4800, 4808]
t0 = time.time()


def log(*a):
    print("%7.2f" % (time.time() - t0), *a, flush=True)


def setpar(s, p):
    if s.parity != p:
        s.flush()
        termios.tcdrain(s.fileno())
        s.parity = p


def send(s, variant, tele):
    if variant == "8N1":
        setpar(s, serial.PARITY_NONE); s.write(tele)
    elif variant == "9b-first":
        setpar(s, serial.PARITY_MARK); s.write(tele[:1])
        setpar(s, serial.PARITY_SPACE); s.write(tele[1:])
    elif variant == "9b-addr":
        setpar(s, serial.PARITY_MARK); s.write(b"\x20")
        setpar(s, serial.PARITY_SPACE); s.write(tele)
    elif variant == "mark":
        setpar(s, serial.PARITY_MARK); s.write(tele)
    elif variant == "space":
        setpar(s, serial.PARITY_SPACE); s.write(tele)
    s.flush()
    termios.tcdrain(s.fileno())


def listen(s, t):
    end, d = time.time() + t, b""
    while time.time() < end:
        x = s.read(256)
        if x:
            d += x
        else:
            time.sleep(0.003)
    return d


hits = 0
for baud in BAUDS:
    for variant in ("8N1", "9b-first", "9b-addr", "mark", "space"):
        try:
            s = serial.Serial(port, baud, bytesize=8, parity=serial.PARITY_NONE, timeout=0)
        except Exception as e:
            log("baud %d: %s" % (baud, e)); break
        s.reset_input_buffer()
        for name, tele in (("I", INIT), ("D", DIAG), ("I", INIT)):
            send(s, variant, tele)
            d = listen(s, 0.25)
            if d and d != b"\x00":
                hits += 1
                log("HIT %6d %-8s %s -> %s" % (baud, variant, name, d.hex(" ")))
                d2 = listen(s, 2.0)
                if d2:
                    log("    more %s" % d2.hex(" "))
            elif d:
                log("    %6d %-8s %s -> lone 00" % (baud, variant, name))
        s.close()
    log("baud %d done" % baud)
log("finished, %d hits" % hits)

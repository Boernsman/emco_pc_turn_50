#!/usr/bin/env python3
"""X9A000 start sequence over RS-232 as WinNC / EMCO _mtdiag do it: 9600 8N1, init 'I', key table 'K', diag 'D'.
Phase A: port open with DTR/RTS on, panel is power-cycled by the user (it must start after the PC).
Phase B: send the sequence, then log everything while keys are pressed.

    python3 emco_keyboards/tools/emco_x9a_start.py /dev/ttyUSB0 <key table>

The key table is EMCO's _mttest$.dat from your own WinNC/diagnostics installation (not included here).
Protocol: emco_keyboards/PROTOCOL.md, section "EMCO X9A000"."""
import serial, sys, time
port = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyUSB0"
table = open(sys.argv[2] if len(sys.argv) > 2 else "mttest.dat", "rb").read()
t0 = time.time()
def log(*a): print("%7.2f" % (time.time() - t0), *a, flush=True)
def tele(body):                      # body = [len, 20, FA, cmd, ...] with len = len(body); add checksum
    b = bytearray(body); b[0] = len(b) + 1
    return bytes(b) + bytes([sum(b) & 0xFF])
count = table[4]
recs = [table[0x80 + 8 * i: 0x88 + 8 * i] for i in range(count)]
entries = [bytes([r[6], 1 if r[3] & 0x80 else 0, r[4], r[5]]) for r in recs]
frames, i = [], 0
while i < len(entries):
    chunk = entries[i:i + 23]; i += len(chunk)
    last = 0x45 if i >= len(entries) else 0
    frames.append(tele([0, 0x20, 0xFA, 0x4B, len(chunk), last] + list(b"".join(chunk))))
INIT = tele([0, 0x20, 0xFA, 0x49, 0xFA])
DIAG = tele([0, 0x20, 0xFA, 0x44, 0xFA])
log("init", INIT.hex(" "), "| diag", DIAG.hex(" "), "| %d table entries in %d K telegrams, first %s"
    % (len(entries), len(frames), frames[0][:16].hex(" ")))
s = serial.Serial(port, 9600, bytesize=8, parity="N", stopbits=1, timeout=0)
s.dtr = True; s.rts = True
def listen(t, label=""):
    end, d = time.time() + t, b""
    last = (s.cts, s.dsr, s.cd, s.ri)
    while time.time() < end:
        x = s.read(256)
        if x:
            d += x; log("RX", label, x.hex(" "))
        st = (s.cts, s.dsr, s.cd, s.ri)
        if st != last:
            log("lines CTS=%d DSR=%d DCD=%d RI=%d" % st); last = st
        time.sleep(0.005)
    return d
log("PHASE A (60 s): switch the panel OFF now, wait 5 s, switch it ON again")
listen(60, "A")
log("PHASE B: sending init, key table, diag")
s.write(INIT); s.flush(); listen(0.5, "after I")
for n, f in enumerate(frames):
    s.write(f); s.flush(); listen(0.3, "after K%d" % n)
s.write(DIAG); s.flush(); listen(0.5, "after D")
s.write(INIT); s.flush(); listen(0.5, "after I#2")
log("PHASE C (60 s): press keys / turn knobs now")
listen(60, "C")
log("done")

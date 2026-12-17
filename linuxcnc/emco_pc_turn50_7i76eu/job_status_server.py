#!/usr/bin/env python3
"""Job status web page (plus an optional software stop) for the EMCO PC Turn 50 LinuxCNC config.

    ./job_status_server.py [--host 0.0.0.0] [--port 8080] [--interval 0.5] [--allow-estop] [--demo]

Serves these URLs and nothing else:
    GET  /             status page (refreshes itself once per second)
    GET  /api/status   the same data as JSON
    POST /api/estop    only with --allow-estop: puts LinuxCNC into E-STOP

Status is only READ: linuxcnc.stat() and a few HAL pin values. The error channel is never
opened (reading it would take messages away from the GUI).

The one action is the stop. It sends linuxcnc.command().state(STATE_ESTOP), the same as the
E-STOP button of the screen. In this config that drops drives-enable (OUTPUT1) and the spindle
and coolant outputs. It does NOT open the hardwired E-stop chain (S1 -> K1/K2) and is NOT a
safety function: it depends on the network, the browser, this process and LinuxCNC. The red
mushroom buttons on the machine remain the emergency stop. There is no reset, machine-on, start
or any other command: resetting is only possible at the machine. Every stop request is logged
with the client address. Cross-site requests are refused (JSON body + same-origin check), so a
foreign web page cannot trigger it through a browser on the shop network.
Every other method/URL is answered with 405/404.

It runs as the systemd user service emco-job-status (systemd/, installed by setup.sh) and
waits for LinuxCNC while it is not running; it can also be run by hand. --demo serves
made-up values without LinuxCNC (for trying the page).
There is no login: only bind it to a network you trust (--host 127.0.0.1 = this PC only).
"""
import argparse
import json
import math
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    import linuxcnc
except ImportError:          # --demo on a PC without LinuxCNC
    linuxcnc = None
try:
    import hal
except ImportError:
    hal = None

# HAL pins read for the page (missing pins are shown as unknown)
HAL_PINS = {
    'parts_done': 'bitcrush_lathe.parts-done',   # created by the QtVCP screen
    'spindle_rps': 'spindle.0.speed-in',         # encoder feedback, rev/s
    'spindle_at_speed': 'spindle.0.at-speed',
    'turret_station': 'emco-turret.0.station',
}

_snapshot = {'online': False, 'message': 'starting'}
_lock = threading.Lock()
_estop_lock = threading.Lock()
_estop_enabled = False
_demo = False


def _log(msg):
    print(time.strftime('%Y-%m-%d %H:%M:%S ') + 'job status: ' + msg, flush=True)


def _send_estop():
    """Put LinuxCNC into E-STOP. Returns (ok, message)."""
    if _demo:
        with _lock:
            _snapshot['machine'] = 'E-STOP'
        return True, 'demo: E-STOP simulated'
    with _estop_lock:
        try:
            cmd = linuxcnc.command()
            cmd.state(linuxcnc.STATE_ESTOP)
            cmd.wait_complete(1.0)
        except Exception as e:
            return False, 'E-STOP command failed: %s' % e
    # confirm with a fresh status read
    try:
        st = linuxcnc.stat()
        st.poll()
        if st.task_state == linuxcnc.STATE_ESTOP:
            return True, 'LinuxCNC is in E-STOP'
        return False, 'E-STOP sent but LinuxCNC does not report E-STOP'
    except Exception as e:
        return False, 'E-STOP sent, state unknown: %s' % e


# ------------------------------------------------------------------ helpers
def _hal_value(name):
    if hal is None:
        return None
    try:
        return hal.get_value(name)
    except Exception:
        return None


class _LineCounter:
    """Counts the lines of the loaded program once per file (and when it changes on disk)."""

    def __init__(self):
        self._key = None
        self._lines = 0

    def lines(self, path):
        if not path:
            return 0
        try:
            st = os.stat(path)
        except OSError:
            return 0
        key = (path, st.st_mtime, st.st_size)
        if key != self._key:
            try:
                with open(path, 'r', errors='replace') as f:
                    self._lines = sum(1 for _ in f)
            except OSError:
                self._lines = 0
            self._key = key
        return self._lines


class _RunTimer:
    """Tracks the run time of the current / last program run from the interpreter state."""

    def __init__(self):
        self.start = None
        self.last = None

    def update(self, running):
        now = time.time()
        if running and self.start is None:
            self.start = now
        elif not running and self.start is not None:
            self.last = now - self.start
            self.start = None
        if self.start is not None:
            return now - self.start
        return self.last


# ------------------------------------------------------------------ LinuxCNC poller
def _poll_linuxcnc(interval):
    stat = linuxcnc.stat()
    lines = _LineCounter()
    timer = _RunTimer()
    task_state = {linuxcnc.STATE_ESTOP: 'E-STOP', linuxcnc.STATE_ESTOP_RESET: 'OFF',
                  linuxcnc.STATE_ON: 'ON', linuxcnc.STATE_OFF: 'OFF'}
    task_mode = {linuxcnc.MODE_MANUAL: 'MANUAL', linuxcnc.MODE_AUTO: 'AUTO', linuxcnc.MODE_MDI: 'MDI'}
    interp = {linuxcnc.INTERP_IDLE: 'IDLE', linuxcnc.INTERP_READING: 'RUNNING',
              linuxcnc.INTERP_PAUSED: 'PAUSED', linuxcnc.INTERP_WAITING: 'RUNNING'}
    while True:
        try:
            stat.poll()
        except linuxcnc.error as e:
            with _lock:
                _snapshot.clear()
                _snapshot.update({'online': False, 'message': 'LinuxCNC not running (%s)' % e,
                                  'time': time.time()})
            timer.update(False)
            time.sleep(max(interval, 2.0))
            continue

        in_auto = stat.task_mode == linuxcnc.MODE_AUTO
        running = in_auto and stat.interp_state != linuxcnc.INTERP_IDLE
        total = lines.lines(stat.file)
        line = stat.motion_line if running else 0
        if stat.interp_state == linuxcnc.INTERP_PAUSED:
            state = 'PAUSED'
        elif running:
            state = 'RUNNING'
        else:
            state = 'IDLE'

        # work coordinates: machine position minus G5x, G92 and tool offset (X, Z = axes 0, 2)
        pos = stat.actual_position
        off = [stat.g5x_offset[i] + stat.g92_offset[i] + stat.tool_offset[i] for i in range(9)]
        diameter = 70 in stat.gcodes            # G7 active (gcodes are stored x10)
        x = pos[0] - off[0]
        rps = _hal_value(HAL_PINS['spindle_rps'])
        spindle = stat.spindle[0] if stat.spindle else {}

        data = {
            'online': True,
            'time': time.time(),
            'machine': task_state.get(stat.task_state, '?'),
            'mode': task_mode.get(stat.task_mode, '?'),
            'interp': interp.get(stat.interp_state, '?'),
            'state': state,
            'homed': all(stat.homed[j] for j in range(stat.joints)),
            'program': os.path.basename(stat.file) if stat.file else '',
            'line': line,
            'total_lines': total,
            'progress': (min(line, total) / total) if (running and total) else (None if not total else 0.0),
            'run_time': timer.update(running),
            'parts_done': _hal_value(HAL_PINS['parts_done']),
            'tool': stat.tool_in_spindle,
            'turret_station': _hal_value(HAL_PINS['turret_station']),
            'x': x * 2.0 if diameter else x,
            'x_mode': 'DIA' if diameter else 'RAD',
            'z': pos[2] - off[2],
            'feed_override': stat.feedrate,
            'rapid_override': stat.rapidrate,
            'spindle_override': spindle.get('override'),
            'spindle_cmd_rpm': spindle.get('speed'),
            'spindle_rpm': (rps * 60.0) if rps is not None else None,
            'spindle_at_speed': _hal_value(HAL_PINS['spindle_at_speed']),
            'velocity': stat.current_vel * 60.0,       # mm/min
            'coolant': bool(stat.flood),
            'estop_enabled': _estop_enabled,
        }
        with _lock:
            _snapshot.clear()
            _snapshot.update(data)
        time.sleep(interval)


def _poll_demo(interval):
    t0 = time.time()
    while True:
        with _lock:
            stopped = _snapshot.get('machine') == 'E-STOP'
        if stopped:                     # demo: stays stopped until the server is restarted
            time.sleep(interval)
            continue
        t = time.time() - t0
        cycle = t % 90.0
        running = cycle < 75.0
        total = 412
        line = int(total * cycle / 75.0) if running else 0
        data = {
            'online': True, 'demo': True, 'time': time.time(), 'machine': 'ON', 'mode': 'AUTO',
            'interp': 'RUNNING' if running else 'IDLE', 'state': 'RUNNING' if running else 'IDLE',
            'homed': True, 'program': 'flange_demo.ngc', 'line': line, 'total_lines': total,
            'progress': line / total if running else 0.0, 'run_time': cycle if running else 75.0,
            'parts_done': int(t // 90.0), 'tool': 1 + int(cycle // 25) % 3, 'turret_station': 1 + int(cycle // 25) % 3,
            'x': 20 + 8 * math.sin(t / 3), 'x_mode': 'DIA', 'z': -30 + 25 * math.cos(t / 5),
            'feed_override': 1.0, 'rapid_override': 1.0, 'spindle_override': 1.0,
            'spindle_cmd_rpm': 1200 if running else 0, 'spindle_rpm': (1200 + 5 * math.sin(t)) if running else 0,
            'spindle_at_speed': running, 'velocity': 80 if running else 0, 'coolant': running,
            'estop_enabled': _estop_enabled,
        }
        with _lock:
            _snapshot.clear()
            _snapshot.update(data)
        time.sleep(interval)


# ------------------------------------------------------------------ HTTP
PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PC Turn 50 · job status</title>
<style>
:root{--bg:#0F1115;--panel:#171A21;--border:#262A33;--text:#E6E8EC;--muted:#9AA1AD;--accent:#F5A524;
      --ok:#56D364;--info:#79B8FF;--err:#FF7B72}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.4 Inter,system-ui,sans-serif}
header{display:flex;align-items:center;gap:12px;padding:14px 18px;border-bottom:1px solid var(--border);flex-wrap:wrap}
header h1{font-size:16px;margin:0 auto 0 0}
.pill{padding:4px 10px;border-radius:13px;font-size:12px;font-weight:600;background:#1E222A;color:var(--muted)}
.pill.ok{background:#1C2B20;color:var(--ok)}.pill.info{background:#1C2433;color:var(--info)}
.pill.warn{background:#2A2418;color:var(--accent)}.pill.err{background:#2D1517;color:var(--err)}
main{max-width:960px;margin:0 auto;padding:18px;display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.card{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:14px 16px}
.wide{grid-column:1/-1}
h2{font-size:12px;font-weight:600;color:var(--muted);margin:0 0 8px;letter-spacing:.06em}
.big{font:600 28px/1.2 "JetBrains Mono",ui-monospace,monospace}
.mono{font-family:"JetBrains Mono",ui-monospace,monospace}
.muted{color:var(--muted);font-size:13px}
.bar{height:8px;background:#1E222A;border-radius:4px;overflow:hidden;margin:10px 0 6px}
.bar>div{height:100%;width:0;background:var(--accent);transition:width .4s}
dl{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin:0}
dt{color:var(--muted)}dd{margin:0;text-align:right;font-family:"JetBrains Mono",ui-monospace,monospace}
#stopcard{display:none;align-items:center;gap:16px;flex-wrap:wrap}.estop #stopcard{display:flex}
#stop{flex:none;width:150px;height:150px;border-radius:50%;border:6px solid #FFD33D;background:#DA3633;color:#fff;
      font:800 22px/1.1 Inter,system-ui,sans-serif;cursor:pointer;box-shadow:0 0 0 4px #2D1517;touch-action:manipulation}
#stop:active{background:#B62324}#stop:disabled{opacity:.5;cursor:default}
#stopnote{flex:1;min-width:220px}#stopmsg{font-weight:600;margin-top:6px}
#offline{display:none}.off #offline{display:block}.off .live{opacity:.35}
</style></head><body>
<header><h1>PC Turn 50 · job status</h1>
<span id="p-state" class="pill">–</span><span id="p-machine" class="pill">–</span><span id="p-homed" class="pill">–</span></header>
<main>
<section id="stopcard" class="card wide"><button id="stop" type="button">STOP</button>
<div id="stopnote"><h2>SOFTWARE STOP</h2><div class="muted">Puts LinuxCNC into E-STOP: drives disabled, spindle and
coolant off. Not a safety E-stop: in an emergency use the red E-stop button on the machine. Reset only at the machine.</div>
<div id="stopmsg"></div></div></section>
<div id="offline" class="card wide"><h2>OFFLINE</h2><div id="msg" class="muted"></div></div>
<section class="card wide live"><h2>PROGRAM</h2>
<div class="big" id="program">–</div>
<div class="bar"><div id="bar"></div></div>
<div class="muted"><span id="pct">–</span> · line <span id="line">–</span> · run <span id="runtime">–</span> · parts <span id="parts">–</span></div>
</section>
<section class="card live"><h2>POSITION</h2><dl>
<dt>X <span id="xmode"></span></dt><dd id="x">–</dd><dt>Z</dt><dd id="z">–</dd><dt>Velocity</dt><dd id="vel">–</dd></dl></section>
<section class="card live"><h2>SPINDLE</h2><dl>
<dt>Actual</dt><dd id="rpm">–</dd><dt>Commanded</dt><dd id="cmd">–</dd><dt>At speed</dt><dd id="atspeed">–</dd>
<dt>Coolant</dt><dd id="coolant">–</dd></dl></section>
<section class="card live"><h2>TOOL &amp; OVERRIDES</h2><dl>
<dt>Tool</dt><dd id="tool">–</dd><dt>Turret station</dt><dd id="station">–</dd>
<dt>Feed</dt><dd id="fo">–</dd><dt>Rapid</dt><dd id="ro">–</dd><dt>Spindle</dt><dd id="so">–</dd></dl></section>
</main>
<script>
const $=id=>document.getElementById(id);
const num=(v,d=3)=>v==null?'–':Number(v).toFixed(d);
const pct=v=>v==null?'–':Math.round(v*100)+' %';
const yn=v=>v==null?'–':(v?'yes':'no');
const hms=s=>{if(s==null)return'–';s=Math.floor(s);return[s/3600|0,(s/60|0)%60,s%60].map(n=>String(n).padStart(2,'0')).join(':')};
function pill(el,text,cls){el.textContent=text;el.className='pill '+(cls||'')}
async function tick(){
  let d;
  try{d=await (await fetch('api/status',{cache:'no-store'})).json()}catch(e){d={online:false,message:'web server not reachable'}}
  document.body.classList.toggle('off',!d.online);
  document.body.classList.toggle('estop',!!d.estop_enabled);
  if(!d.online){$('msg').textContent=d.message||'';pill($('p-state'),'OFFLINE','err');pill($('p-machine'),'–');pill($('p-homed'),'–');return}
  pill($('p-state'),d.state+(d.demo?' (demo)':''),{RUNNING:'ok',PAUSED:'warn'}[d.state]||'');
  pill($('p-machine'),'MACHINE '+d.machine,{ON:'ok','E-STOP':'err'}[d.machine]||'');
  pill($('p-homed'),d.homed?'HOMED':'NOT HOMED',d.homed?'info':'warn');
  $('program').textContent=d.program||'no program loaded';
  $('bar').style.width=((d.progress||0)*100)+'%';
  $('pct').textContent=pct(d.progress);
  $('line').textContent=d.total_lines?(d.line+' / '+d.total_lines):'–';
  $('runtime').textContent=hms(d.run_time);
  $('parts').textContent=d.parts_done==null?'–':d.parts_done;
  $('x').textContent=num(d.x);$('xmode').textContent=d.x_mode==='DIA'?'(Ø)':'(r)';$('z').textContent=num(d.z);
  $('vel').textContent=num(d.velocity,0)+' mm/min';
  $('rpm').textContent=d.spindle_rpm==null?'–':num(Math.abs(d.spindle_rpm),0)+' rpm';
  $('cmd').textContent=d.spindle_cmd_rpm==null?'–':num(Math.abs(d.spindle_cmd_rpm),0)+' rpm';
  $('atspeed').textContent=yn(d.spindle_at_speed);$('coolant').textContent=yn(d.coolant);
  $('tool').textContent=d.tool>0?'T'+String(d.tool).padStart(2,'0'):'none';
  $('station').textContent=d.turret_station>0?d.turret_station:'–';
  $('fo').textContent=pct(d.feed_override);$('ro').textContent=pct(d.rapid_override);$('so').textContent=pct(d.spindle_override);
}
$('stop').addEventListener('click',async()=>{
  const b=$('stop');b.disabled=true;$('stopmsg').textContent='sending…';
  try{
    const r=await fetch('api/estop',{method:'POST',headers:{'Content-Type':'application/json'},body:'{"estop":true}',cache:'no-store'});
    const d=await r.json();$('stopmsg').textContent=(r.ok?'✔ ':'✘ ')+d.message;
  }catch(e){$('stopmsg').textContent='✘ not sent: web server not reachable – use the E-stop on the machine'}
  b.disabled=false;tick();
});
tick();setInterval(tick,1000);
</script></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    server_version = 'emco-job-status'

    def _send(self, code, body, ctype):
        data = body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    def do_GET(self):
        path = self.path.split('?', 1)[0]
        if path in ('/', '/index.html'):
            self._send(200, PAGE, 'text/html; charset=utf-8')
        elif path == '/api/status':
            with _lock:
                body = json.dumps(_snapshot)
            self._send(200, body, 'application/json')
        else:
            self._send(404, 'not found\n', 'text/plain; charset=utf-8')

    do_HEAD = do_GET

    def _same_origin(self):
        """Browsers send Origin on POST; it must name this server. Non-browser clients may omit it."""
        origin = self.headers.get('Origin')
        if origin is None:
            return True
        host = self.headers.get('Host', '')
        return origin in ('http://' + host, 'https://' + host)

    def do_POST(self):
        path = self.path.split('?', 1)[0]
        if path != '/api/estop' or not _estop_enabled:
            return self._not_allowed()
        client = self.client_address[0]
        # a JSON content type cannot be sent cross-site without a CORS preflight, which this server never grants
        ctype = self.headers.get('Content-Type', '').split(';')[0].strip().lower()
        if ctype != 'application/json' or not self._same_origin():
            _log('E-STOP request from %s refused (cross-site or wrong content type)' % client)
            return self._send(403, json.dumps({'ok': False, 'message': 'refused'}), 'application/json')
        length = min(int(self.headers.get('Content-Length') or 0), 1024)
        self.rfile.read(length)
        ok, msg = _send_estop()
        _log('E-STOP requested from %s: %s' % (client, msg))
        self._send(200 if ok else 500, json.dumps({'ok': ok, 'message': msg}), 'application/json')

    def _not_allowed(self):
        self.send_response(405)
        self.send_header('Allow', 'GET, HEAD, POST' if _estop_enabled else 'GET, HEAD')
        self.send_header('Content-Length', '0')
        self.end_headers()

    do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _not_allowed

    def log_message(self, fmt, *args):      # keep the LinuxCNC terminal quiet
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--host', default='0.0.0.0', help='address to listen on (default 0.0.0.0 = all networks)')
    ap.add_argument('--port', type=int, default=8080)
    ap.add_argument('--interval', type=float, default=0.5, help='LinuxCNC poll interval in s')
    ap.add_argument('--allow-estop', action='store_true',
                    help='show the STOP button and accept POST /api/estop (software stop, not a safety E-stop)')
    ap.add_argument('--demo', action='store_true', help='serve made-up values, no LinuxCNC needed')
    args = ap.parse_args()
    global _estop_enabled, _demo
    _estop_enabled = args.allow_estop
    _demo = args.demo

    if args.demo:
        target = _poll_demo
    elif linuxcnc is None:
        ap.error('the linuxcnc Python module is not available (run on the LinuxCNC PC, or use --demo)')
    else:
        target = _poll_linuxcnc
    threading.Thread(target=target, args=(args.interval,), daemon=True).start()

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.daemon_threads = True
    _log('http://%s:%d/ (%s)' % (args.host, args.port,
         'status + software stop' if _estop_enabled else 'read-only'))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()

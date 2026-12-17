#!/usr/bin/env python3
"""Render preview images of the QtVCP screen bitcrush_lathe without LinuxCNC.

    python3 build/qtvcp/render_preview.py [--out docs/images]     (needs PyQt5: pip install PyQt5)

Loads the real bitcrush_lathe.ui and bitcrush_lathe.qss. The qtvcp widget classes are replaced by
plain Qt stand-ins, filled with sample values of one consistent turning job (the DRO, DTG, spindle,
tool and progress match the current program line). The toolpath preview and the program listing
are drawn by this script, because the real ones (OpenGL backplot, QScintilla editor) need LinuxCNC.
The turret is the handler's own TurretWidget.

Writes  bitcrush_lathe_preview.png   (Auto page, the main view)
        bitcrush_lathe_settings.png  (Settings page with the machine status grid)
Fonts: Inter and JetBrains Mono when installed; otherwise Inter Tight / Menlo / the Qt default.
"""
import argparse
import importlib.util
import os
import sys
import types

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PyQt5 import QtCore, QtGui, QtWidgets, uic  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCREEN = os.path.join(ROOT, 'linuxcnc', 'emco_pc_turn50_7i76eu', 'qtvcp', 'screens', 'bitcrush_lathe')

ACCENT = '#F5A524'

# ------------------------------------------------------------------ sample job
PROGRAM_NAME = 'flansch_m8.ngc'
PROGRAM = [
    'G7 G18 G21 G40 G80 G90 G95',
    'T0303 (FINISH VCMT 0802)',
    'G96 S180 D2000 M3 M8',
    'G0 X32.0 Z2.0',
    'G0 X12.0',
    'G1 Z0.0 F0.08',
    'X16.0 Z-2.0',
    'Z-12.0',
    'X22.0',
    'X24.0 Z-13.0',
    'Z-30.0',
    'X30.0',
    'G0 X32.0 Z2.0',
    'M9 M5',
    'M30',
]
CURRENT_LINE = 11            # 1-based: "Z-30.0" is being cut
TOOL_POS = (24.0, -24.815)   # diameter, Z
# finishing profile (diameter, Z) and the rapid moves
PROFILE = [(12.0, 0.0), (16.0, -2.0), (16.0, -12.0), (22.0, -12.0), (24.0, -13.0), (24.0, -30.0), (30.0, -30.0)]
RAPIDS = [[(32.0, 2.0), (12.0, 2.0), (12.0, 0.0)], [(30.0, -30.0), (32.0, -30.0), (32.0, 2.0)]]
STOCK = (30.0, -36.0)        # stock diameter, length


# ------------------------------------------------------------------ stand-ins for the qtvcp widgets
class ActionButton(QtWidgets.QPushButton):
    pass


class AxisToolButton(QtWidgets.QToolButton):
    pass


class DROLabel(QtWidgets.QLabel):
    pass


class StatusLabel(QtWidgets.QLabel):
    pass


class StateLabel(QtWidgets.QLabel):
    pass


class StatusSlider(QtWidgets.QSlider):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRange(0, 150)


class FileManager(QtWidgets.QWidget):
    pass


class MDIHistory(QtWidgets.QWidget):
    pass


class ToolOffsetView(QtWidgets.QTableView):
    pass


class OriginOffsetView(QtWidgets.QTableView):
    pass


class MachineLog(QtWidgets.QTextEdit):
    pass


class ScreenOptions(QtWidgets.QWidget):
    pass


class GCodeGraphics(QtWidgets.QWidget):
    """XZ lathe preview: stock, finished contour, rapids and the tool at its current position."""

    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.fillRect(self.rect(), QtGui.QColor('#0F1115'))
        w, h = self.width(), self.height()
        # world: Z horizontal (+Z right), radius vertical, upper half above the centre line
        z_min, z_max = STOCK[1] - 4, 6.0
        r_max = 18.0
        scale = min((w - 40) / (z_max - z_min), (h - 30) / (2 * r_max))
        cx = w / 2 - (z_min + z_max) / 2 * scale
        cy = h / 2

        def pt(dia, z):
            return QtCore.QPointF(cx + z * scale, cy - dia / 2 * scale)

        def mirror(dia, z):
            return QtCore.QPointF(cx + z * scale, cy + dia / 2 * scale)

        # grid
        p.setPen(QtGui.QPen(QtGui.QColor('#1A1D24'), 1))
        for z in range(-40, 10, 5):
            p.drawLine(pt(-2 * r_max, z), pt(2 * r_max, z))
        for r in range(-15, 20, 5):
            p.drawLine(pt(2 * r, z_min), pt(2 * r, z_max))
        # centre line
        pen = QtGui.QPen(QtGui.QColor('#3A3F4A'), 1, QtCore.Qt.DashDotLine)
        p.setPen(pen)
        p.drawLine(pt(0, z_min), pt(0, z_max))
        # stock (both halves)
        sd, sl = STOCK
        p.setPen(QtGui.QPen(QtGui.QColor('#3A3F4A'), 1))
        p.setBrush(QtGui.QColor('#161920'))
        p.drawRect(QtCore.QRectF(pt(sd, sl), mirror(sd, 0)))
        # finished part (filled, both halves)
        poly = [pt(0, 0)] + [pt(d, z) for d, z in PROFILE] + [pt(0, PROFILE[-1][1])]
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor('#20232B'))
        p.drawPolygon(QtGui.QPolygonF(poly))
        p.drawPolygon(QtGui.QPolygonF([mirror(0, 0)] + [mirror(d, z) for d, z in PROFILE] + [mirror(0, PROFILE[-1][1])]))
        p.setPen(QtGui.QPen(QtGui.QColor('#3A3F4A'), 1))
        p.drawPolyline(QtGui.QPolygonF([mirror(d, z) for d, z in PROFILE]))
        # rapids
        p.setPen(QtGui.QPen(QtGui.QColor('#9AA1AD'), 1, QtCore.Qt.DashLine))
        p.setBrush(QtCore.Qt.NoBrush)
        for path in RAPIDS:
            p.drawPolyline(QtGui.QPolygonF([pt(d, z) for d, z in path]))
        # feed moves: done part bright, the rest dimmed
        done = [pt(d, z) for d, z in PROFILE[:5]] + [pt(*TOOL_POS)]
        rest = [pt(*TOOL_POS)] + [pt(d, z) for d, z in PROFILE[5:]]
        p.setPen(QtGui.QPen(QtGui.QColor(ACCENT), 2.2))
        p.drawPolyline(QtGui.QPolygonF(done))
        p.setPen(QtGui.QPen(QtGui.QColor('#7A5A22'), 1.6))
        p.drawPolyline(QtGui.QPolygonF(rest))
        # tool: 35° insert nose at the current position, pointing to -X
        tip = pt(*TOOL_POS)
        tool = QtGui.QPolygonF([tip, tip + QtCore.QPointF(-4, -22), tip + QtCore.QPointF(14, -22)])
        p.setPen(QtGui.QPen(QtGui.QColor('#E6E8EC'), 1))
        p.setBrush(QtGui.QColor('#3A3F4A'))
        p.drawPolygon(tool)
        p.setBrush(QtGui.QColor(ACCENT))
        p.setPen(QtCore.Qt.NoPen)
        p.drawEllipse(tip, 2.5, 2.5)
        p.end()


class GcodeDisplay(QtWidgets.QFrame):
    """Program listing with line numbers and the current line marked like the QScintilla editor."""

    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.fillRect(self.rect(), QtGui.QColor('#171A21'))
        font = QtGui.QFont('JetBrains Mono')
        font.setPixelSize(13)
        p.setFont(font)
        lh = 22
        y0 = 4
        for i, text in enumerate(PROGRAM):
            n = i + 1
            y = y0 + i * lh
            if y + lh > self.height():
                break
            if n == CURRENT_LINE:
                p.fillRect(QtCore.QRectF(0, y, self.width(), lh), QtGui.QColor('#2A2418'))
                p.fillRect(QtCore.QRectF(0, y, 3, lh), QtGui.QColor(ACCENT))
            p.setPen(QtGui.QColor('#6E7681'))
            p.drawText(QtCore.QRectF(8, y, 32, lh), QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter, str(n))
            p.setPen(QtGui.QColor('#FFFFFF' if n == CURRENT_LINE else ('#C9CED6' if n < CURRENT_LINE else '#9AA1AD')))
            p.drawText(QtCore.QRectF(52, y, self.width() - 60, lh), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, text)
        p.end()


STANDINS = {
    'qtvcp.widgets.action_button': ['ActionButton'],
    'qtvcp.widgets.axis_tool_button': ['AxisToolButton'],
    'qtvcp.widgets.dro_widget': ['DROLabel'],
    'qtvcp.widgets.status_label': ['StatusLabel'],
    'qtvcp.widgets.state_label': ['StateLabel'],
    'qtvcp.widgets.status_slider': ['StatusSlider'],
    'qtvcp.widgets.gcode_graphics': ['GCodeGraphics'],
    'qtvcp.widgets.gcode_editor': ['GcodeDisplay'],
    'qtvcp.widgets.file_manager': ['FileManager'],
    'qtvcp.widgets.mdi_history': ['MDIHistory'],
    'qtvcp.widgets.tool_offsetview': ['ToolOffsetView'],
    'qtvcp.widgets.origin_offsetview': ['OriginOffsetView'],
    'qtvcp.widgets.machine_log': ['MachineLog'],
    'qtvcp.widgets.screen_options': ['ScreenOptions'],
}


def install_stub_modules():
    """Fake qtvcp / linuxcnc / hal modules: for the .ui custom widgets and for importing the handler."""
    g = globals()
    for name in ('qtvcp', 'qtvcp.widgets'):
        sys.modules[name] = types.ModuleType(name)
    for modname, classes in STANDINS.items():
        mod = types.ModuleType(modname)
        for c in classes:
            setattr(mod, c, g[c])
        sys.modules[modname] = mod

    class _Any:
        def __init__(self, *a, **k):
            pass

        def __getattr__(self, name):
            return lambda *a, **k: None

    core = types.ModuleType('qtvcp.core')
    core.Status = core.Action = core.Info = _Any
    sys.modules['qtvcp.core'] = core
    logger = types.ModuleType('qtvcp.logger')
    logger.getLogger = lambda name: _Any()
    sys.modules['qtvcp.logger'] = logger
    sys.modules['qtvcp'].logger = logger
    sys.modules['linuxcnc'] = types.ModuleType('linuxcnc')
    sys.modules['hal'] = types.ModuleType('hal')


def load_handler():
    path = os.path.join(SCREEN, 'bitcrush_lathe_handler.py')
    spec = importlib.util.spec_from_file_location('bitcrush_lathe_handler', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def setup_fonts():
    db = QtGui.QFontDatabase()
    families = set(db.families())
    if 'Inter' not in families:
        for alt in ('Inter Tight', 'Helvetica Neue', 'Arial'):
            if alt in families:
                QtGui.QFont.insertSubstitution('Inter', alt)
                break
    if 'JetBrains Mono' not in families:
        for alt in ('Menlo', 'DejaVu Sans Mono', 'Courier New'):
            if alt in families:
                QtGui.QFont.insertSubstitution('JetBrains Mono', alt)
                break


def repolish(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def set_pill(widget, text, state):
    widget.setText(text)
    widget.setProperty('state', state)
    repolish(widget)


def fill_sample(w, handler):
    f = w.findChild
    set_pill(f(QtWidgets.QLabel, 'lbl_pill_machine'), '● MACHINE ON', 'ok')
    set_pill(f(QtWidgets.QLabel, 'lbl_pill_homed'), 'HOMED', 'info')
    set_pill(f(QtWidgets.QLabel, 'lbl_pill_modal'), 'G54 · mm · G18', 'accent')
    f(QtWidgets.QLabel, 'lbl_machine_name').setText('EMCO-PC-Turn-50')
    f(QtWidgets.QPushButton, 'btn_power').setChecked(True)

    texts = {
        'lbl_x_mode': 'DIAMETER', 'dro_x': '%10.3f' % TOOL_POS[0], 'dro_x_mach': '31.588', 'dro_x_dtg': '0.000',
        'lbl_z_mode': 'G54', 'dro_z': '%10.3f' % TOOL_POS[1], 'dro_z_mach': '-131.630', 'dro_z_dtg': '-5.185',
        'lbl_spindle_rpm': '1995', 'lbl_spindle_cmd': 'rpm · cmd 2000', 'lbl_spindle_dir': '· CW',
        'lbl_spindle_vc': '· Vc 150 m/min',
        'lbl_filename': PROGRAM_NAME, 'lbl_run_info': 'Parts 12 · run 00:03:41',
        'lbl_tool_number': 'T03', 'lbl_tool_comment': 'FINISH VCMT 0802', 'lbl_tool_geom': 'R0.2 · orient 3',
        'lbl_tool_x_off': '-12.416', 'lbl_tool_z_off': '+3.082',
        'lbl_ov_feed_val': '100%', 'lbl_ov_rapid_val': '50%', 'lbl_ov_spindle_val': '100%',
        'lbl_jog_rate': '300 mm/min',
    }
    for name, text in texts.items():
        f(QtWidgets.QLabel, name).setText(text)
    # G96 active (CSS)
    for name, active in (('lbl_g96', 'true'), ('lbl_g97', 'false')):
        lbl = f(QtWidgets.QLabel, name)
        lbl.setProperty('active', active)
        repolish(lbl)
    f(QtWidgets.QProgressBar, 'bar_spindle').setValue(66)
    f(QtWidgets.QProgressBar, 'bar_program').setValue(int(1000 * CURRENT_LINE / len(PROGRAM)))
    f(QtWidgets.QPushButton, 'btn_spindle_fwd').setChecked(True)
    f(QtWidgets.QPushButton, 'btn_belt2').setChecked(True)
    for n in (1, 2, 3):                                     # locked while the spindle turns
        f(QtWidgets.QPushButton, 'btn_belt%d' % n).setEnabled(False)
    for name, value in (('slider_ov_feed', 100), ('slider_ov_rapid', 50), ('slider_ov_spindle', 100)):
        f(QtWidgets.QSlider, name).setValue(value)
    f(QtWidgets.QPushButton, 'btn_step_0_01').setChecked(True)
    f(QtWidgets.QPushButton, 'btn_coolant').setChecked(True)
    f(QtWidgets.QPushButton, 'btn_light').setChecked(True)

    # turret: the handler's own widget, 6 stations, station 3
    holder = f(QtWidgets.QWidget, 'turret_holder')
    turret = handler.TurretWidget(6, holder)
    holder.layout().addWidget(turret)
    turret.set_active(3)

    # settings page: machine status grid and log
    states = {
        'estop_ok': 'ok', 'estop_s1': 'ok', 'door': 'ok', 'gearcover': 'ok', 'x_limit_ok': 'ok', 'z_limit_ok': 'ok',
        'x_home': 'off', 'z_home': 'off', 'x_bero': 'on', 'z_bero': 'off', 'turret_referenced': 'on',
        'turret_fault': 'off', 'turret_strobe': 'off', 'turret_sync': 'off', 'drive_ni': 'on', 'drive_ia_md': 'on',
    }
    for name, state in states.items():
        lbl = f(QtWidgets.QLabel, 'st_' + name)
        lbl.setProperty('state', state)
        repolish(lbl)
    f(QtWidgets.QTextEdit, 'machinelog').setPlainText(
        '07:58:12  Machine on\n07:58:40  Homing X, Z complete\n07:59:02  Turret referenced (station 1)\n'
        '08:01:15  Loaded %s\n08:01:31  Tool change T03\n08:02:05  Program started' % PROGRAM_NAME)


def select_tab(w, index, name):
    stack = w.findChild(QtWidgets.QStackedWidget, 'stack_pages')
    stack.setCurrentIndex(index)
    w.findChild(QtWidgets.QPushButton, 'btn_tab_%s' % name).setChecked(True)
    w.findChild(QtWidgets.QFrame, 'card_preview').setVisible(index in (0, 1, 2))


def grab(w, path):
    for _ in range(3):
        QtWidgets.QApplication.processEvents()
    w.grab().save(path)
    print('wrote', path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=os.path.join(ROOT, 'docs', 'images'))
    args = ap.parse_args()

    install_stub_modules()
    app = QtWidgets.QApplication(sys.argv[:1])
    setup_fonts()
    handler = load_handler()
    w = uic.loadUi(os.path.join(SCREEN, 'bitcrush_lathe.ui'))
    with open(os.path.join(SCREEN, 'bitcrush_lathe.qss')) as fh:
        app.setStyleSheet(fh.read())
    fill_sample(w, handler)
    w.resize(1280, 800)
    w.show()

    os.makedirs(args.out, exist_ok=True)
    select_tab(w, 2, 'auto')
    grab(w, os.path.join(args.out, 'bitcrush_lathe_preview.png'))
    select_tab(w, 5, 'settings')
    grab(w, os.path.join(args.out, 'bitcrush_lathe_settings.png'))


if __name__ == '__main__':
    main()

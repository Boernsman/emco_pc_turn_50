############################################################################
# bitcrush_lathe_handler.py  -  QtVCP handler for the bitcrush_lathe screen
#
# Emco PC Turn 50 retrofit (X, Z, 6-station turret, Mesa 7I76EU).
# Most of the screen is driven by stock QtVCP widgets (DROLabel, StatusLabel,
# ActionButton, StatusSlider, GCodeGraphics, ...). This handler only does:
#   - mode tab buttons  -> page stack (+ LinuxCNC mode change when idle)
#   - status pills (machine state / homed / modal G5x-units-plane)
#   - G96 / G97 segmented display, spindle direction text and speed bar
#   - turret graphic (custom painted widget, see TurretWidget)
#   - tool nose radius / orientation text
#   - program progress bar, elapsed run time, completed-part counter
#   - single block mode for the Cycle Start button
#   - Fit / Files / MDI send buttons
#   - softkeys F1-F8 of the EMCO machine keyboard (pins softkey-1..8, netted in emco_panel.hal):
#     F1-F6 = the six pages (view only, the panel's mode selector sets the mode), F7 = Files, F8 = Fit
#   - EMCO machine I/O (replaces the AXIS pyVCP panel, nets in postgui.hal):
#     belt step selector, work light, machine status grid, turret station
#     from emco-turret
# Everything shown comes from LinuxCNC status - no simulated values.
############################################################################
import os
import time

import linuxcnc
import hal

from PyQt5 import QtCore, QtGui, QtWidgets

from qtvcp.core import Status, Action, Info
from qtvcp import logger

LOG = logger.getLogger(__name__)
STATUS = Status()
ACTION = Action()
INFO = Info()

# number of turret stations: [TURRET]STATIONS in the INI, this is the fallback.
# The drawn station comes from the HAL pin turret-station (emco-turret.0.station);
# while that is 0 (not referenced / not connected) tool N is shown in station ((N-1) % n)+1.
TURRET_STATIONS = 6

# machine status grid: HAL in pin -> (label object name, kind)
#   'safety': true = ok (green), false = fault (red)
#   'fault' : true = fault (red), false = off
#   'state' : true = on (blue),  false = off
STATUS_PINS = [
    ('estop-ok', 'safety'), ('estop-s1', 'safety'), ('door', 'safety'), ('gearcover', 'safety'),
    ('x-limit-ok', 'safety'), ('z-limit-ok', 'safety'), ('x-home', 'state'), ('z-home', 'state'),
    ('x-bero', 'state'), ('z-bero', 'state'), ('turret-referenced', 'state'), ('turret-fault', 'fault'),
    ('turret-strobe', 'state'), ('turret-sync', 'state'), ('drive-ni', 'state'), ('drive-ia-md', 'state'),
]

ACCENT = '#F5A524'

# stack_pages indexes (must match the order of pages in the .ui)
PAGE_MANUAL, PAGE_MDI, PAGE_AUTO, PAGE_TOOLS, PAGE_OFFSETS, PAGE_SETTINGS = range(6)
# pages that show the toolpath preview card above the page
PREVIEW_PAGES = (PAGE_MANUAL, PAGE_MDI, PAGE_AUTO)


class TurretWidget(QtWidgets.QWidget):
    """Simple painted turret: N stations on a disc, active station in accent.

    Station 1 is drawn at the 3 o'clock (cutting) position as in the mockup,
    the others follow counter-clockwise. Purely a display - no HAL.
    """

    def __init__(self, stations=TURRET_STATIONS, parent=None):
        super(TurretWidget, self).__init__(parent)
        self._stations = stations
        self._active = 0
        self.setMinimumSize(96, 96)
        self.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)

    def set_active(self, station):
        self._active = station
        self.setToolTip('Turret station %d' % station if station else 'No tool')
        self.update()

    def sizeHint(self):
        return QtCore.QSize(96, 96)

    def paintEvent(self, event):
        import math
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        side = min(self.width(), self.height())
        p.translate(self.width() / 2.0, self.height() / 2.0)
        p.scale(side / 96.0, side / 96.0)
        # body
        p.setPen(QtGui.QPen(QtGui.QColor('#333844'), 2))
        p.setBrush(QtGui.QColor('#1E222A'))
        p.drawEllipse(QtCore.QPointF(0, 0), 38, 38)
        p.setPen(QtGui.QPen(QtGui.QColor('#333844'), 1))
        p.setBrush(QtGui.QColor('#0F1115'))
        p.drawEllipse(QtCore.QPointF(0, 0), 10, 10)
        # stations
        p.setPen(QtCore.Qt.NoPen)
        for i in range(self._stations):
            station = i + 1
            # rotate so that the active station sits at 3 o'clock
            offset = (self._active - 1) if self._active else 0
            ang = 2 * math.pi * (i - offset) / self._stations
            x, y = 30 * math.cos(ang), -30 * math.sin(ang)
            if station == self._active:
                p.setBrush(QtGui.QColor(ACCENT))
                p.drawEllipse(QtCore.QPointF(x, y), 8, 8)
            else:
                p.setBrush(QtGui.QColor('#3A3F4A'))
                p.drawEllipse(QtCore.QPointF(x, y), 6, 6)
        p.end()


class HandlerClass:

    ########################
    # **** INITIALIZE **** #
    ########################
    def __init__(self, halcomp, widgets, paths):
        self.hal = halcomp
        self.w = widgets
        self.PATHS = paths

        self._total_lines = 0
        self._run_start = None
        self._run_counted = False      # a program run in auto mode is in progress
        self._run_aborted = False
        self._parts = 0
        self._last_elapsed_text = ''
        self._plane = 'G18'
        self._units = 'mm'
        self._system = 'G54'
        self._step_mode_connected = False
        self._stations = TURRET_STATIONS
        self._tool = 0
        self._hal_station = None
        self._status_cache = {}

        STATUS.connect('state-estop', lambda w: self._set_machine_pill('E-STOP', 'err'))
        STATUS.connect('state-estop-reset', lambda w: self._set_machine_pill('MACHINE OFF', 'off'))
        STATUS.connect('state-on', lambda w: self._set_machine_pill('● MACHINE ON', 'ok'))
        STATUS.connect('state-off', lambda w: self._set_machine_pill('MACHINE OFF', 'off'))
        STATUS.connect('all-homed', lambda w: self._set_pill(self.w.lbl_pill_homed, 'HOMED', 'info'))
        STATUS.connect('not-all-homed', lambda w, data: self._set_pill(self.w.lbl_pill_homed, 'NOT HOMED', 'warn'))
        STATUS.connect('user-system-changed', lambda w, data: self._modal_system(data))
        STATUS.connect('metric-mode-changed', lambda w, data: self._modal_units(data))
        STATUS.connect('g-code-changed', lambda w, data: self._modal_plane(data))

        STATUS.connect('css-mode', lambda w, data: self._spindle_mode(data))
        STATUS.connect('spindle-control-changed', lambda w, num, enabled, direction, at_speed:
                       self._spindle_dir(enabled, direction))
        STATUS.connect('actual-spindle-speed-changed', lambda w, rpm: self._spindle_bar(rpm))

        STATUS.connect('tool-in-spindle-changed', lambda w, tool: self._tool_changed(tool))
        STATUS.connect('tool-info-changed', lambda w, info: self._tool_info(info))

        STATUS.connect('file-loaded', lambda w, filename: self._file_loaded(filename))
        STATUS.connect('line-changed', lambda w, line: self._line_changed(line))
        STATUS.connect('interp-run', lambda w: self._interp_run())
        STATUS.connect('interp-idle', lambda w: self._interp_idle())
        STATUS.connect('periodic', lambda w: self._periodic())

    ##########################################
    # Special Functions called from QtVCP
    ##########################################

    # widgets are instantiated, HAL pins are built but HAL is not set ready
    def initialized__(self):
        self._load_bundled_fonts()

        # machine name from the INI, falls back to the .ui text
        try:
            name = INFO.INI.find('EMC', 'MACHINE')
            if name:
                self.w.lbl_machine_name.setText(name)
        except Exception:
            pass

        # HAL pin: number of completed program runs (parts)
        self.h_parts = self.hal.newpin('parts-done', hal.HAL_S32, hal.HAL_OUT)

        # EMCO machine I/O pins (netted in postgui.hal)
        self.h_belt2 = self.hal.newpin('belt2', hal.HAL_BIT, hal.HAL_OUT)
        self.h_belt3 = self.hal.newpin('belt3', hal.HAL_BIT, hal.HAL_OUT)
        self.h_light = self.hal.newpin('light', hal.HAL_BIT, hal.HAL_OUT)
        self.h_turret_station = self.hal.newpin('turret-station', hal.HAL_S32, hal.HAL_IN)
        self.h_status = [(self.hal.newpin(pin, hal.HAL_BIT, hal.HAL_IN),
                          getattr(self.w, 'st_' + pin.replace('-', '_')), kind)
                         for pin, kind in STATUS_PINS]
        for n in (1, 2, 3):
            getattr(self.w, 'btn_belt%d' % n).toggled.connect(self._belt_changed)
        self.w.btn_light.toggled.connect(lambda state: self.h_light.set(bool(state)))

        # turret graphic goes into the placeholder from the .ui
        try:
            self._stations = int(INFO.INI.find('TURRET', 'STATIONS') or TURRET_STATIONS)
        except (TypeError, ValueError):
            self._stations = TURRET_STATIONS
        self.turret = TurretWidget(self._stations, self.w.turret_holder)
        self.w.turret_holder.layout().addWidget(self.turret)

        # mode tabs
        self._tab_buttons = [self.w.btn_tab_manual, self.w.btn_tab_mdi, self.w.btn_tab_auto,
                             self.w.btn_tab_tools, self.w.btn_tab_offsets, self.w.btn_tab_settings]
        for index, button in enumerate(self._tab_buttons):
            button.clicked.connect(lambda checked, i=index: self.select_page(i, change_mode=True))
        self.select_page(PAGE_AUTO, change_mode=False)

        # softkeys F1..F8 of the EMCO machine keyboard; polled fast enough to catch a short tap
        self.h_softkeys = [self.hal.newpin('softkey-%d' % n, hal.HAL_BIT, hal.HAL_IN) for n in range(1, 9)]
        self._softkey_state = [False] * 8
        self._softkey_timer = QtCore.QTimer()
        self._softkey_timer.timeout.connect(self._poll_softkeys)
        self._softkey_timer.start(20)

        # offset tables: QtVCP sizes the columns once, before the values are in -> keep the value
        # columns fitted to their content, the last (name / comment) column takes the rest
        for view in (self.w.originoffsetview, self.w.tooloffsetview):
            hh = view.horizontalHeader()
            for col in range(hh.count() - 1):
                hh.setSectionResizeMode(col, QtWidgets.QHeaderView.ResizeToContents)
            hh.setStretchLastSection(True)

        # preview header
        self._fix_preview_scaling()
        self._fit_machine_without_program()
        self.w.btn_view_fit.clicked.connect(self._view_fit)
        self.w.btn_files.toggled.connect(lambda state: self.w.stack_auto.setCurrentIndex(1 if state else 0))
        self.w.btn_mdi_send.clicked.connect(self.w.mdihistory.run_command)

        # stop / estop / machine off mark the current run as not completed
        self.w.btn_stop.pressed.connect(self._mark_aborted)
        STATUS.connect('state-estop', lambda w: self._mark_aborted())
        STATUS.connect('state-off', lambda w: self._mark_aborted())

        # single block: Cycle Start steps one block at a time while checked
        self.w.btn_single_block.toggled.connect(self._single_block_toggled)

        # initial pill text
        self._update_modal_pill()
        self._update_run_info()

    def closing_cleanup__(self):
        pass

    #######################
    # callbacks from STATUS
    #######################
    def _set_pill(self, widget, text, state):
        widget.setText(text)
        widget.setProperty('state', state)
        self._repolish(widget)

    def _set_machine_pill(self, text, state):
        self._set_pill(self.w.lbl_pill_machine, text, state)

    def _modal_system(self, data):
        convert = {'1': 'G54', '2': 'G55', '3': 'G56', '4': 'G57', '5': 'G58', '6': 'G59',
                   '7': 'G59.1', '8': 'G59.2', '9': 'G59.3'}
        self._system = convert.get(str(data), 'G5x')
        self._update_modal_pill()

    def _modal_units(self, metric):
        self._units = 'mm' if metric else 'inch'
        self._update_modal_pill()

    def _modal_plane(self, gcodes):
        for plane in ('G17', 'G18', 'G19'):
            if plane in gcodes.split():
                self._plane = plane
                break
        self._update_modal_pill()

    def _update_modal_pill(self):
        self.w.lbl_pill_modal.setText('%s · %s · %s' % (self._system, self._units, self._plane))

    def _spindle_mode(self, css):
        self.w.lbl_g96.setProperty('active', 'true' if css else 'false')
        self.w.lbl_g97.setProperty('active', 'false' if css else 'true')
        self._repolish(self.w.lbl_g96)
        self._repolish(self.w.lbl_g97)

    def _spindle_dir(self, enabled, direction):
        if not enabled or direction == 0:
            text = '· stopped'
        elif direction > 0:
            text = '· CW'
        else:
            text = '· CCW'
        self.w.lbl_spindle_dir.setText(text)
        # the belt can only be changed with the spindle stopped
        running = bool(enabled and direction != 0)
        for n in (1, 2, 3):
            getattr(self.w, 'btn_belt%d' % n).setEnabled(not running)

    def _spindle_bar(self, rpm):
        top = float(INFO.MAX_SPINDLE_SPEED or 0)
        value = int(min(abs(rpm) / top * 100.0, 100)) if top > 0 else 0
        self.w.bar_spindle.setValue(value)

    def _tool_changed(self, tool):
        self._tool = tool
        self._update_turret()

    def _update_turret(self):
        if not hasattr(self, 'turret'):
            return
        station = self._hal_station or 0
        if station <= 0:
            station = ((self._tool - 1) % self._stations) + 1 if self._tool > 0 else 0
        self.turret.set_active(station)

    def _belt_changed(self, _state):
        # mux-belt: belt1 = in0, belt2 = in1 (sel0), belt3 = in2 (sel1)
        self.h_belt2.set(self.w.btn_belt2.isChecked())
        self.h_belt3.set(self.w.btn_belt3.isChecked())

    def _poll_machine_io(self):
        if not hasattr(self, 'h_status'):
            return
        station = self.h_turret_station.get()
        if station != self._hal_station:
            self._hal_station = station
            self._update_turret()
        for pin, widget, kind in self.h_status:
            value = bool(pin.get())
            if self._status_cache.get(widget) == value:
                continue
            self._status_cache[widget] = value
            if kind == 'safety':
                state = 'ok' if value else 'err'
            elif kind == 'fault':
                state = 'err' if value else 'off'
            else:
                state = 'on' if value else 'off'
            widget.setProperty('state', state)
            self._repolish(widget)

    def _tool_info(self, info):
        try:
            if info.id <= 0:
                self.w.lbl_tool_geom.setText('no tool')
                return
            radius = info.diameter / 2.0
            self.w.lbl_tool_geom.setText('R%.3g · orient %d' % (radius, info.orientation))
        except Exception as e:
            LOG.debug('tool info not available: {}'.format(e))
            self.w.lbl_tool_geom.setText('')

    def _file_loaded(self, filename):
        self._total_lines = 0
        try:
            with open(filename, 'r', errors='replace') as f:
                self._total_lines = sum(1 for _ in f)
        except Exception as e:
            LOG.debug('could not count lines of {}: {}'.format(filename, e))
        self.w.bar_program.setValue(0)
        # a new program resets the part counter
        self._parts = 0
        self.h_parts.set(0)
        self._last_elapsed_text = ''
        self._update_run_info()
        # leave the file browser once something is loaded
        self.w.btn_files.setChecked(False)

    def _line_changed(self, line):
        if self._total_lines > 0:
            self.w.bar_program.setValue(int(min(line, self._total_lines) * 1000 / self._total_lines))

    def _interp_run(self):
        if STATUS.is_auto_mode() and not self._run_counted:
            self._run_counted = True
            self._run_aborted = False
            self._run_start = time.time()
            # follow the program: show the Auto page while running
            self.select_page(PAGE_AUTO, change_mode=False)

    def _interp_idle(self):
        if self._run_counted:
            if not self._run_aborted:
                self._parts += 1
                self.h_parts.set(self._parts)
                self.w.bar_program.setValue(1000)
            self._run_counted = False
            self._run_start = None
            self._update_run_info()

    def _mark_aborted(self):
        if self._run_counted:
            self._run_aborted = True

    def _periodic(self):
        self._poll_machine_io()
        if self._run_start is None:
            return
        elapsed = int(time.time() - self._run_start)
        text = '%02d:%02d:%02d' % (elapsed // 3600, (elapsed // 60) % 60, elapsed % 60)
        if text != self._last_elapsed_text:
            self._last_elapsed_text = text
            self._update_run_info()

    def _update_run_info(self):
        text = 'Parts %d' % self._parts
        if self._last_elapsed_text:
            text += ' · run %s' % self._last_elapsed_text
        if self.w.btn_single_block.isChecked():
            text += ' · single block'
        self.w.lbl_run_info.setText(text)

    #######################
    # button callbacks
    #######################
    def select_page(self, index, change_mode=True):
        self._tab_buttons[index].setChecked(True)
        self.w.stack_pages.setCurrentIndex(index)
        # A QStackedWidget is as tall as its tallest page (Settings), even while a short one is shown.
        # On the pages with the preview that does not fit under it: only the shown page may count.
        stack = self.w.stack_pages
        for i in range(stack.count()):
            policy = QtWidgets.QSizePolicy.Expanding if i == index else QtWidgets.QSizePolicy.Ignored
            stack.widget(i).setSizePolicy(policy, policy)
        stack.updateGeometry()
        self.w.card_preview.setVisible(index in PREVIEW_PAGES)
        if not change_mode:
            return
        # only change the LinuxCNC mode when it is safe to do so
        if not (STATUS.machine_is_on() and STATUS.is_interp_idle()):
            return
        if index == PAGE_MANUAL:
            ACTION.SET_MANUAL_MODE()
        elif index == PAGE_MDI:
            ACTION.SET_MDI_MODE()
        elif index == PAGE_AUTO:
            ACTION.SET_AUTO_MODE()

    def _poll_softkeys(self):
        for i, pin in enumerate(self.h_softkeys):
            down = bool(pin.get())
            if down == self._softkey_state[i]:
                continue
            self._softkey_state[i] = down
            if not down:
                continue
            if i < len(self._tab_buttons):            # F1..F6: page only, the mode selector sets the mode
                self.select_page(i, change_mode=False)
            elif i == 6:                              # F7: file browser on the Auto page
                if self.w.stack_pages.currentIndex() != PAGE_AUTO:
                    self.select_page(PAGE_AUTO, change_mode=False)
                    self.w.btn_files.setChecked(True)
                else:
                    self.w.btn_files.toggle()
            elif i == 7:                              # F8: fit the preview to the program
                self._view_fit()

    def _fix_preview_scaling(self):
        """With QT_SCALE_FACTOR (bin/emco-qtvcp scales the 1280x800 layout to the monitor) the OpenGL
        preview passes its size in logical pixels to glViewport and only fills a corner. Give it the
        size in physical pixels and convert the mouse positions it uses for pan, zoom and picking."""
        g = self.w.gcodegraphics
        try:
            ratio = float(g.devicePixelRatioF())
        except Exception:
            return
        if abs(ratio - 1.0) < 0.01:
            return
        g.winfo_width = lambda: int(round(g.geometry().width() * ratio))
        g.winfo_height = lambda: int(round(g.geometry().height() * ratio))
        def scaled_xy(fn):
            return lambda x, y, *a: fn(int(round(x * ratio)), int(round(y * ratio)), *a)
        def scaled_y(fn):
            return lambda y, *a: fn(int(round(y * ratio)), *a)
        for name in ('select_prime', 'recordMouse', 'translateOrRotate', 'rotateOrTranslate', 'set_prime'):
            if hasattr(g, name):
                setattr(g, name, scaled_xy(getattr(g, name)))
        for name in ('startZoom', 'continueZoom'):
            if hasattr(g, name):
                setattr(g, name, scaled_y(getattr(g, name)))
        LOG.info('preview scaled for device pixel ratio {:.2f}'.format(ratio))

    def _fit_machine_without_program(self):
        """Fit of the XZ preview. Without a program LinuxCNC fits a fixed 3-unit box around the origin;
        on this lathe Z runs from 0 to -228 mm, so the machine envelope ran off the left edge: fit the
        soft limits instead (a loaded program still fits to the program). Also corrects the zoom for
        the lathe view, see below."""
        g = self.w.gcodegraphics
        original = g.extents_info

        def extents_info():
            if getattr(g, 'canon', None):
                return original()
            try:
                lo, hi = g.soft_limits()
            except Exception:
                return original()
            mid, size = [], []
            for a, b in zip(lo[:3], hi[:3]):
                if abs(a) > 1e6 or abs(b) > 1e6 or b <= a:   # axis without limits (Y on a lathe)
                    mid.append(0.0)
                    size.append(0.0)
                else:
                    mid.append((a + b) / 2.0)
                    size.append(b - a)
            return mid, size
        g.extents_info = extents_info

        # glnav's fit treats the second extent as the vertical one; in the lathe views (y, y2) Z is
        # horizontal and X vertical, so a long part (or the 228 mm Z travel) came out about 4x too small.
        # Ortho half width k = distance ** 0.5556 (qt5_graphics.redraw_ortho), so distance = k ** 1.8.
        original_fit = g.set_eyepoint_from_extents

        def set_eyepoint_from_extents(e_x, e_z):
            if getattr(g, 'current_view', 'y') not in ('y', 'y2'):
                return original_fit(e_x, e_z)
            w = max(1, g.winfo_width())
            h = max(1, g.winfo_height())
            k = max(e_z / 2.0, e_x / 2.0 * w / h) * 1.2      # 20 % margin: room for the axis arrows
            k = max(k, 0.5)                       # internal units (inch): at least +/- 12 mm
            g.set_eyepoint(k ** 1.8)
        g.set_eyepoint_from_extents = set_eyepoint_from_extents
        QtCore.QTimer.singleShot(0, self._view_fit)

    def _view_fit(self):
        # re-apply the current view; this re-zooms to the program extents
        try:
            self.w.gcodegraphics.set_current_view()
        except Exception as e:
            LOG.debug('fit view failed: {}'.format(e))

    def _single_block_toggled(self, state):
        # ActionButton(run_action) connects pressed -> action(); swap that slot
        # for our stepping slot while single block is active.
        btn = self.w.btn_cycle_start
        try:
            if state and not self._step_mode_connected:
                btn.pressed.disconnect(btn.action)
                btn.pressed.connect(self._cycle_start_step)
                self._step_mode_connected = True
            elif not state and self._step_mode_connected:
                btn.pressed.disconnect(self._cycle_start_step)
                btn.pressed.connect(btn.action)
                self._step_mode_connected = False
        except TypeError as e:
            LOG.warning('single block toggle: {}'.format(e))
        self._update_run_info()

    def _cycle_start_step(self):
        # same logic as AXIS 'step': start the program in step mode from idle,
        # or execute the next block when paused
        if STATUS.is_auto_running() and not STATUS.is_auto_paused():
            ACTION.cmd.auto(linuxcnc.AUTO_PAUSE)
            return
        ACTION.ensure_mode(linuxcnc.MODE_AUTO)
        ACTION.cmd.auto(linuxcnc.AUTO_STEP)

    #####################
    # general functions #
    #####################
    def _repolish(self, widget):
        widget.style().unpolish(widget)
        widget.style().polish(widget)

    def _load_bundled_fonts(self):
        # optional: drop Inter / JetBrains Mono .ttf files into <screen dir>/fonts/
        try:
            folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
            if os.path.isdir(folder):
                for fn in os.listdir(folder):
                    if fn.lower().endswith(('.ttf', '.otf')):
                        QtGui.QFontDatabase.addApplicationFont(os.path.join(folder, fn))
        except Exception as e:
            LOG.debug('font loading failed: {}'.format(e))

    ##############################
    # required class boiler code #
    ##############################
    def __getitem__(self, item):
        return getattr(self, item)

    def __setitem__(self, item, value):
        return setattr(self, item, value)


################################
# required handler boiler code #
################################
def get_handlers(halcomp, widgets, paths):
    return [HandlerClass(halcomp, widgets, paths)]

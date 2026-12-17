#!/usr/bin/env python3
"""Generator for bitcrush_lathe.ui (Qt Designer XML).

The .ui file is the deliverable; this script only exists so the layout can be
regenerated/edited consistently. Run from the repository root:
    python3 build/qtvcp/gen_ui.py > linuxcnc/emco_pc_turn50_7i76eu/qtvcp/screens/bitcrush_lathe/bitcrush_lathe.ui
All custom-widget property names used here were checked against
LinuxCNC 2.9 lib/python/qtvcp/widgets/*.py.
"""
import sys
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- props ----
def _p(name, body, std=True):
    s = '' if std else ' stdset="0"'
    return '<property name="%s"%s>%s</property>' % (name, s, body)

def S(name, v, std=True):   return _p(name, '<string>%s</string>' % escape(v), std)
def SN(name, v, std=True):  return _p(name, '<string notr="true">%s</string>' % escape(v), std)
def B(name, v, std=True):   return _p(name, '<bool>%s</bool>' % ('true' if v else 'false'), std)
def N(name, v, std=True):   return _p(name, '<number>%d</number>' % v, std)
def D(name, v, std=True):   return _p(name, '<double>%s</double>' % repr(float(v)), std)
def E(name, v):             return _p(name, '<enum>%s</enum>' % v)
def SET(name, v):           return _p(name, '<set>%s</set>' % v)
def SZ(name, w, h):         return _p(name, '<size><width>%d</width><height>%d</height></size>' % (w, h))
def COL(name, hexrgb, std=False):
    r, g, b = int(hexrgb[1:3], 16), int(hexrgb[3:5], 16), int(hexrgb[5:7], 16)
    return _p(name, '<color><red>%d</red><green>%d</green><blue>%d</blue></color>' % (r, g, b), std)
def MIN(w, h):  return SZ('minimumSize', w, h)
def MAX(w, h):  return SZ('maximumSize', w, h)
def FIX(w, h):  return MIN(w, h) + MAX(w, h)
def FIXH(h):    return MIN(0, h) + MAX(16777215, h)
def FIXW(w):    return MIN(w, 0) + MAX(w, 16777215)
def POL(h, v):
    return _p('sizePolicy', '<sizepolicy hsizetype="%s" vsizetype="%s">'
              '<horstretch>0</horstretch><verstretch>0</verstretch></sizepolicy>' % (h, v))
def ROLE(v):    return SN('role', v, std=False)     # dynamic property used by the QSS
def ALIGN(v):   return SET('alignment', v)

# --------------------------------------------------------------- widgets ---
def W(cls, name, props='', layout=None, extra=''):
    out = '<widget class="%s" name="%s">%s' % (cls, name, props)
    if layout is not None:
        out += layout
    out += extra + '</widget>'
    return out

_lay_n = [0]
def L(kind, items, margins=(0, 0, 0, 0), spacing=0, grid=False, extra_props=''):
    _lay_n[0] += 1
    name = '%s_%d' % (kind[1:].lower(), _lay_n[0])
    props = N('spacing', spacing) if not grid else (N('horizontalSpacing', spacing) + N('verticalSpacing', spacing))
    l, t, r, b = margins
    props += N('leftMargin', l) + N('topMargin', t) + N('rightMargin', r) + N('bottomMargin', b)
    body = ''
    for it in items:
        if grid:
            (row, col, w) = it
            body += '<item row="%d" column="%d">%s</item>' % (row, col, w)
        else:
            body += '<item>%s</item>' % it
    return '<layout class="%s" name="%s">%s%s%s</layout>' % (kind, name, props, extra_props, body)

def H(items, **k):  return L('QHBoxLayout', items, **k)
def V(items, **k):  return L('QVBoxLayout', items, **k)
def G(items, **k):  return L('QGridLayout', items, grid=True, **k)

_sp_n = [0]
def SPH():
    _sp_n[0] += 1
    return ('<spacer name="hspacer_%d"><property name="orientation"><enum>Qt::Horizontal</enum></property>'
            '<property name="sizeHint" stdset="0"><size><width>1</width><height>1</height></size></property></spacer>' % _sp_n[0])
def SPV():
    _sp_n[0] += 1
    return ('<spacer name="vspacer_%d"><property name="orientation"><enum>Qt::Vertical</enum></property>'
            '<property name="sizeHint" stdset="0"><size><width>1</width><height>1</height></size></property></spacer>' % _sp_n[0])

def label(name, text, role=None, extra=''):
    return W('QLabel', name, S('text', text) + (ROLE(role) if role else '') + extra)

def card(name, layout, extra=''):
    return W('QFrame', name, ROLE('card') + extra, layout)

def btn(name, text, role='small', extra=''):
    return W('QPushButton', name, S('text', text) + ROLE(role) + E('focusPolicy', 'Qt::NoFocus') + extra)

def abtn(name, text, action_props, role='small', extra=''):
    """qtvcp ActionButton; action_props are the *_action / option properties."""
    return W('ActionButton', name, S('text', text) + ROLE(role) + E('focusPolicy', 'Qt::NoFocus')
             + extra + action_props)

# ============================================================== TOP BAR ====
tabs = ['Manual', 'MDI', 'Auto', 'Tools', 'Offsets', 'Settings']
tab_buttons = [btn('btn_tab_%s' % t.lower(), t, 'tab',
                   B('checkable', True) + B('autoExclusive', True) + B('checked', t == 'Auto') + MIN(0, 44))
               for t in tabs]

top_bar = W('QFrame', 'topBar', FIXH(56), H([
    W('QLabel', 'lbl_logo', S('text', '') + FIX(28, 28) + ROLE('logo')),
    V([label('lbl_machine_name', 'PC Turn 50', 'brandTitle'),
       label('lbl_machine_sub', 'EMCO · Mesa 7I76EU', 'muted11')], spacing=0,
      margins=(0, 0, 40, 0)),
    W('QFrame', 'tabNav', '', H(tab_buttons, spacing=4, margins=(3, 3, 3, 3))),
    SPH(),
    label('lbl_pill_machine', 'MACHINE OFF', 'pill', SN('state', 'off', std=False) + FIXH(28)),
    label('lbl_pill_homed', 'NOT HOMED', 'pill', SN('state', 'warn', std=False) + FIXH(28)),
    label('lbl_pill_modal', 'G54 · mm · G18', 'pill', SN('state', 'accent', std=False) + FIXH(28)),
    abtn('btn_power', 'POWER', B('machine_on_action', True, False), 'power',
         B('checkable', True) + FIXH(40) + MIN(88, 40)),
    abtn('btn_estop', 'E-STOP', B('estop_action', True, False), 'estop',
         B('checkable', True) + FIXH(40) + MIN(96, 40)),
], spacing=16, margins=(16, 0, 16, 0)))

# =========================================================== LEFT COLUMN ===
def dro_card(axis, idx, mode_widget):
    a = axis.lower()
    dro = lambda nm, ref, role: W('DROLabel', nm,
        N('Qjoint_number', idx, False) + N('Qreference_type', ref, False)
        + S('metric_template', '%10.3f', False) + S('imperial_template', '%9.4f', False)
        + B('scaleText', False, False) + ROLE(role)
        + ALIGN('Qt::AlignRight|Qt::AlignVCenter') + S('text', '--------'))
    return card('card_dro_%s' % a, V([
        H([label('lbl_axis_%s' % a, axis, 'axisName'),
           mode_widget,
           SPH(),
           W('AxisToolButton', 'btn_touchoff_%s' % a,
             S('text', 'Touch off') + ROLE('small') + E('focusPolicy', 'Qt::NoFocus')
             + E('popupMode', 'QToolButton::InstantPopup') + E('toolButtonStyle', 'Qt::ToolButtonTextOnly')
             + MIN(0, 44) + S('axis_letter', axis, False)
             + S('dialog_code_string', 'CALCULATOR', False)),
           abtn('btn_zero_%s' % a, 'Zero',
                B('zero_axis_action', True, False) + S('axis_letter', axis, False),
                'small', MIN(0, 44)),
           ], spacing=6),
        dro('dro_%s' % a, 1, 'droBig'),
        H([label('lbl_mach_%s' % a, 'MACH', 'droSmall'),
           dro('dro_%s_mach' % a, 0, 'droSmall'),
           SPH(),
           label('lbl_dtg_%s' % a, 'DTG', 'droSmall'),
           dro('dro_%s_dtg' % a, 2, 'droSmall')], spacing=4),
    ], spacing=2, margins=(16, 14, 16, 14)))

x_mode = W('StateLabel', 'lbl_x_mode', ROLE('axisMode') + B('scaleText', False, False)
           + B('diameter_mode_status', True, False)
           + S('true_textTemplate', 'DIAMETER', False) + S('false_textTemplate', 'RADIUS', False)
           + S('text', 'DIAMETER'))
z_mode = W('StatusLabel', 'lbl_z_mode', ROLE('axisMode') + B('user_system_status', True, False)
           + S('textTemplate', 'G%s', False) + S('text', 'G54'))

spindle_card = card('card_spindle', V([
    H([label('lbl_spindle_title', 'SPINDLE', 'sectionTitle'),
       SPH(),
       W('QFrame', 'spindleModeSeg', ROLE('segment'), H([
           label('lbl_g97', 'G97 RPM', 'segItem', ALIGN('Qt::AlignCenter') + SN('active', 'true', False) + MIN(0, 28)),
           label('lbl_g96', 'G96 CSS', 'segItem', ALIGN('Qt::AlignCenter') + SN('active', 'false', False) + MIN(0, 28)),
       ], spacing=4, margins=(3, 3, 3, 3)))]),
    H([W('StatusLabel', 'lbl_spindle_rpm', ROLE('spindleBig') + B('actual_spindle_speed_status', True, False)
         + S('textTemplate', '%d', False) + S('text', '0')),
       W('StatusLabel', 'lbl_spindle_cmd', ROLE('muted13') + B('requested_spindle_speed_status', True, False)
         + S('textTemplate', 'rpm · cmd %d', False) + S('text', 'rpm · cmd 0')),
       label('lbl_spindle_dir', '· stopped', 'muted13'),
       W('StatusLabel', 'lbl_spindle_vc', ROLE('muted13') + B('actual_surface_speed_status', True, False)
         + S('textTemplate', '· Vc %.0f ft/min', False) + S('alt_textTemplate', '· Vc %.0f m/min', False)
         + S('text', '')),
       SPH()], spacing=10),
    W('QProgressBar', 'bar_spindle', ROLE('spindleBar') + FIXH(6) + N('maximum', 100) + N('value', 0)
      + B('textVisible', False)),
    SPV(),
    # belt step selector -> handler HAL pins belt2 / belt3 -> mux-belt (CLK pulses per spindle rev)
    H([label('lbl_belt_title', 'BELT', 'sectionTitle'), SPH()]
      + [btn('btn_belt%d' % n, '%d · %d–%d' % (n, lo, hi), 'belt',
             B('checkable', True) + B('autoExclusive', True) + B('checked', n == 1) + FIXH(44)
             + S('toolTip', 'Belt step %d: %d–%d rpm' % (n, lo, hi)))
         for n, lo, hi in ((1, 130, 1300), (2, 200, 2000), (3, 300, 3000))], spacing=6),
    G([(0, 0, abtn('btn_spindle_rev', '⟲ CCW', B('spindle_rev_action', True, False), 'spindle',
                   B('checkable', True) + FIXH(44))),
       (0, 1, abtn('btn_spindle_stop', '■ Stop', B('spindle_stop_action', True, False), 'spindle', FIXH(44))),
       (0, 2, abtn('btn_spindle_fwd', '⟳ CW', B('spindle_fwd_action', True, False), 'spindleFwd',
                   B('checkable', True) + FIXH(44)))], spacing=8),
], spacing=10, margins=(16, 14, 16, 14)))

left_col = W('QWidget', 'leftColumn', FIXW(380), V([
    dro_card('X', 0, x_mode),
    dro_card('Z', 2, z_mode),
    spindle_card], spacing=12))

# ========================================================= CENTER COLUMN ===
preview_card = card('card_preview', V([
    H([V([W('StatusLabel', 'lbl_filename', ROLE('fileTitle') + B('filename_status', True, False)
            + S('textTemplate', '%s', False) + S('text', 'No program loaded')),
          label('lbl_run_info', 'Parts 0', 'muted12')], spacing=0),
       SPH(),
       btn('btn_files', 'Files', 'small', MIN(0, 44) + B('checkable', True)),
       abtn('btn_view_xz', 'XZ', B('view_change_action', True, False) + S('view_type_string', 'y', False),
            'small', MIN(0, 44)),
       btn('btn_view_fit', 'Fit', 'small', MIN(0, 44)),
       abtn('btn_view_clear', 'Clear', B('view_change_action', True, False) + S('view_type_string', 'clear', False),
            'small', MIN(0, 44))], spacing=6),
    W('GCodeGraphics', 'gcodegraphics', MIN(0, 250) + POL('Expanding', 'Expanding')
      + S('_view', 'y', False) + B('_dro', False, False) + B('_dtg', False, False)
      + B('_overlay', False, False) + B('_use_gradient_background', False, False)
      + COL('background_color', '#0F1115') + COL('Feed_color', '#F5A524') + COL('Rapid_color', '#9AA1AD')),
    W('QProgressBar', 'bar_program', ROLE('programBar') + FIXH(4) + N('maximum', 1000) + N('value', 0)
      + B('textVisible', False)),
], spacing=8, margins=(14, 12, 14, 12)))

jog = lambda nm, txt, axis, pos: abtn(nm, txt,
    B('jog_joint_pos_action' if pos else 'jog_joint_neg_action', True, False) + S('axis_letter', axis, False),
    'jog', MIN(96, 64))

page_manual = W('QWidget', 'page_manual', '', V([card('card_manual', V([
    label('lbl_manual_title', 'JOG', 'sectionTitle'),
    H([SPH(),
       G([(0, 1, jog('btn_jog_x_pos', 'X+', 'X', True)),
          (1, 0, jog('btn_jog_z_neg', 'Z−', 'Z', False)),
          (1, 2, jog('btn_jog_z_pos', 'Z+', 'Z', True)),
          (2, 1, jog('btn_jog_x_neg', 'X−', 'X', False))], spacing=8),
       SPH(),
       V([label('lbl_jog_rate_title', 'Jog rate', 'muted13'),
          W('StatusLabel', 'lbl_jog_rate', ROLE('ovValue') + B('jograte_status', True, False)
            + S('textTemplate', '%4.1f in/min', False) + S('alt_textTemplate', '%4.0f mm/min', False)),
          W('StatusSlider', 'slider_jog_rate', ROLE('ovSlider') + E('orientation', 'Qt::Horizontal') + FIXH(44)
            + MIN(220, 44) + B('jograte_rate', True, False)),
          abtn('btn_home_all', 'Home all', B('home_action', True, False) + N('joint_number', -1, False),
               'medium', MIN(0, 52)),
          SPV()], spacing=8),
       ], spacing=24),
], spacing=12, margins=(16, 14, 16, 14)))]))

page_mdi = W('QWidget', 'page_mdi', '', V([card('card_mdi', V([
    label('lbl_mdi_title', 'MDI', 'sectionTitle'),
    W('MDIHistory', 'mdihistory', POL('Expanding', 'Expanding') + B('soft_keyboard_option', False, False)),
    H([SPH(), btn('btn_mdi_send', 'Send MDI', 'medium', MIN(140, 52))]),
], spacing=10, margins=(16, 14, 16, 14)))]))

page_auto = W('QWidget', 'page_auto', '', V([
    W('QStackedWidget', 'stack_auto', ROLE('gcodeCard') + N('currentIndex', 0),
      None,
      W('QWidget', 'auto_gcode', '', V([
          W('GcodeDisplay', 'gcode_display', E('frameShape', 'QFrame::NoFrame')
            + B('auto_show_mdi_status', False, False) + B('auto_show_manual_status', False, False))],
          margins=(0, 8, 0, 8)))
      + W('QWidget', 'auto_files', '', V([
          W('FileManager', 'filemanager', POL('Expanding', 'Expanding'))], margins=(8, 8, 8, 8)))),
]))

page_tools = W('QWidget', 'page_tools', '', V([card('card_tools', V([
    label('lbl_tools_title', 'TOOL TABLE', 'sectionTitle'),
    W('ToolOffsetView', 'tooloffsetview', POL('Expanding', 'Expanding') + B('alternatingRowColors', True)),
], spacing=10, margins=(16, 14, 16, 14)))]))

page_offsets = W('QWidget', 'page_offsets', '', V([card('card_offsets', V([
    label('lbl_offsets_title', 'WORK OFFSETS', 'sectionTitle'),
    W('OriginOffsetView', 'originoffsetview', POL('Expanding', 'Expanding') + B('alternatingRowColors', True)
      + S('dialog_code_string', 'CALCULATOR', False)),
], spacing=10, margins=(16, 14, 16, 14)))]))

screen_options = W('ScreenOptions', 'screen_options', FIX(1, 1)
    + B('notify_option', True, False) + B('catch_close_option', True, False)
    + B('catch_errors_option', True, False) + B('play_sounds_option', False, False)
    + B('use_pref_file_option', True, False)
    + B('closeDialog_option', True, False) + B('messageDialog_option', True, False)
    + B('entryDialog_option', True, False) + B('calculatorDialog_option', True, False)
    + B('fileDialog_option', True, False) + B('toolDialog_option', False, False)
    + B('toolOffsetDialog_option', False, False) + B('originOffsetDialog_option', False, False)
    + B('keyboardDialog_option', False, False) + B('versaProbeDialog_option', False, False)
    + B('macroTabDialog_option', False, False) + B('camViewDialog_option', False, False)
    + B('machineLogDialog_option', False, False) + B('runFromLineDialog_option', False, False)
    + B('focusOverlay_option', False, False))

# (HAL pin of component bitcrush_lathe, label) - the handler creates the pins and colours the labels
STATUS_ITEMS = [
    ('estop-ok', 'E-stop chain'), ('estop-s1', 'E-stop S1'), ('door', 'Door closed'), ('gearcover', 'Gear cover'),
    ('x-limit-ok', 'X limits'), ('z-limit-ok', 'Z limits'), ('x-home', 'X ref switch'), ('z-home', 'Z ref switch'),
    ('x-bero', 'X Bero'), ('z-bero', 'Z Bero'), ('turret-referenced', 'Turret ref.'), ('turret-fault', 'Turret fault'),
    ('turret-strobe', 'Turret STROBE'), ('turret-sync', 'Turret SYNC'), ('drive-ni', 'Drive NI'),
    ('drive-ia-md', 'Drive IA MD'),
]

page_settings = W('QWidget', 'page_settings', '', V([card('card_settings', V([
    label('lbl_settings_title', 'MACHINE', 'sectionTitle'),
    H([abtn('btn_settings_home', 'Home all', B('home_action', True, False) + N('joint_number', -1, False),
            'medium', MIN(0, 52)),
       abtn('btn_settings_unhome', 'Unhome all', B('unhome_action', True, False) + N('joint_number', -1, False),
            'medium', MIN(0, 52)),
       abtn('btn_settings_load', 'Load…', B('load_dialog_action', True, False), 'medium', MIN(0, 52)),
       SPH(),
       abtn('btn_settings_exit', 'Exit', B('exit_action', True, False), 'medium', MIN(0, 52))], spacing=8),
    label('lbl_status_title', 'MACHINE STATUS', 'sectionTitle'),
    G([(i // 4, i % 4, label('st_%s' % pin.replace('-', '_'), text, 'status',
                             SN('state', 'off', std=False) + MIN(0, 32) + ALIGN('Qt::AlignCenter')))
       for i, (pin, text) in enumerate(STATUS_ITEMS)], spacing=6),
    label('lbl_log_title', 'MACHINE LOG', 'sectionTitle'),
    W('MachineLog', 'machinelog', POL('Expanding', 'Expanding')),
    screen_options,
], spacing=10, margins=(16, 14, 16, 14)))]))

stack_pages = W('QStackedWidget', 'stack_pages', N('currentIndex', 2) + POL('Expanding', 'Expanding'), None,
                page_manual + page_mdi + page_auto + page_tools + page_offsets + page_settings)

center_col = W('QWidget', 'centerColumn', POL('Expanding', 'Preferred'), V([preview_card, stack_pages], spacing=12))

# ========================================================== RIGHT COLUMN ===
def ov_row(key, title, status_prop, slider_prop, color_role):
    return V([H([label('lbl_ov_%s' % key, title, 'ovLabel'), SPH(),
                 W('StatusLabel', 'lbl_ov_%s_val' % key, ROLE('ovValue') + B(status_prop, True, False)
                   + S('textTemplate', '%d%%', False) + S('text', '100%'))]),
              W('StatusSlider', 'slider_ov_%s' % key, ROLE(color_role) + E('orientation', 'Qt::Horizontal')
                + FIXH(44) + B(slider_prop, True, False))], spacing=2)

def step_btn(nm, txt, mm, inch):
    return abtn(nm, txt, B('jog_incr_action', True, False) + D('incr_mm_number', mm, False)
                + D('incr_imperial_number', inch, False), 'step',
                B('checkable', True) + B('autoExclusive', True) + FIXH(44) + MIN(0, 44))

tool_card = card('card_tool', V([
    label('lbl_tool_title', 'TOOL', 'sectionTitle'),
    H([W('QWidget', 'turret_holder', FIX(96, 96), V([], margins=(0, 0, 0, 0))),
       V([W('StatusLabel', 'lbl_tool_number', ROLE('toolNumber') + B('tool_number_status', True, False)
            + S('textTemplate', 'T%02d', False) + S('text', 'T00')),
          W('StatusLabel', 'lbl_tool_comment', ROLE('toolComment') + B('tool_comment_status', True, False)
            + S('text', '')),
          label('lbl_tool_geom', '', 'muted12'),
          SPV()], spacing=2)], spacing=14),
    G([(0, 0, W('QFrame', 'well_tool_x', ROLE('well'), V([
            label('lbl_tool_x_title', 'X offset', 'wellTitle'),
            W('StatusLabel', 'lbl_tool_x_off', ROLE('wellValue') + B('tool_offset_status', True, False)
              + N('index_number', 0, False) + S('textTemplate', '%+.4f', False) + S('alt_textTemplate', '%+.3f', False))],
            margins=(8, 8, 8, 8)))),
       (0, 1, W('QFrame', 'well_tool_z', ROLE('well'), V([
            label('lbl_tool_z_title', 'Z offset', 'wellTitle'),
            W('StatusLabel', 'lbl_tool_z_off', ROLE('wellValue') + B('tool_offset_status', True, False)
              + N('index_number', 2, False) + S('textTemplate', '%+.4f', False) + S('alt_textTemplate', '%+.3f', False))],
            margins=(8, 8, 8, 8))))], spacing=8),
], spacing=8, margins=(16, 14, 16, 14)), POL('Preferred', 'Maximum'))

override_card = card('card_overrides', V([
    label('lbl_ov_title', 'OVERRIDES', 'sectionTitle'),
    ov_row('feed', 'Feed', 'feed_override_status', 'feed_rate', 'ovFeed'),
    ov_row('rapid', 'Rapid', 'rapid_override_status', 'rapid_rate', 'ovRapid'),
    ov_row('spindle', 'Spindle', 'spindle_override_status', 'spindle_rate', 'ovSpindle'),
    SPV(),
    label('lbl_jogstep_title', 'JOG STEP', 'sectionTitle'),
    W('QWidget', 'jogStepGroup', '', G([
        (0, 0, step_btn('btn_step_cont', 'Cont', 0.0, 0.0)),
        (0, 1, step_btn('btn_step_0_1', '0.1', 0.1, 0.01)),
        (0, 2, step_btn('btn_step_0_01', '0.01', 0.01, 0.001)),
        (0, 3, step_btn('btn_step_0_001', '0.001', 0.001, 0.0001))], spacing=6)),
], spacing=10, margins=(16, 14, 16, 14)), POL('Preferred', 'Expanding'))

right_col = W('QWidget', 'rightColumn', FIXW(300), V([tool_card, override_card], spacing=12))

main_area = W('QWidget', 'mainArea', POL('Preferred', 'Expanding'),
              H([left_col, center_col, right_col], spacing=12, margins=(12, 12, 12, 12)))

# ============================================================ BOTTOM BAR ===
bottom_bar = W('QWidget', 'bottomBar', FIXH(84), H([
    abtn('btn_cycle_start', '▶  CYCLE START', B('run_action', True, False), 'cycleStart', FIX(220, 64)),
    abtn('btn_feed_hold', '❚❚  FEED HOLD', B('pause_action', True, False), 'feedHold',
         B('checkable', True) + FIX(180, 64)),
    abtn('btn_stop', '■  STOP', B('abort_action', True, False), 'stop', FIX(140, 64)),
    SPH(),
    btn('btn_single_block', 'Single block', 'option', B('checkable', True) + FIXH(52)),
    abtn('btn_opt_stop', 'M1 Opt. stop', B('optional_stop_action', True, False), 'option',
         B('checkable', True) + FIXH(52)),
    abtn('btn_coolant', 'Coolant', B('flood_action', True, False), 'option', B('checkable', True) + FIXH(52)),
    btn('btn_light', 'Light', 'option', B('checkable', True) + FIXH(52)),
], spacing=12, margins=(12, 0, 12, 12)))

central = W('QWidget', 'centralwidget', '', V([top_bar, main_area, bottom_bar], spacing=0))

CUSTOM = [
    ('ActionButton', 'QPushButton', 'qtvcp.widgets.action_button'),
    ('AxisToolButton', 'QToolButton', 'qtvcp.widgets.axis_tool_button'),
    ('DROLabel', 'QLabel', 'qtvcp.widgets.dro_widget'),
    ('StatusLabel', 'QLabel', 'qtvcp.widgets.status_label'),
    ('StateLabel', 'QLabel', 'qtvcp.widgets.state_label'),
    ('StatusSlider', 'QSlider', 'qtvcp.widgets.status_slider'),
    ('GCodeGraphics', 'QWidget', 'qtvcp.widgets.gcode_graphics'),
    ('GcodeDisplay', 'QFrame', 'qtvcp.widgets.gcode_editor'),
    ('FileManager', 'QWidget', 'qtvcp.widgets.file_manager'),
    ('MDIHistory', 'QWidget', 'qtvcp.widgets.mdi_history'),
    ('ToolOffsetView', 'QTableView', 'qtvcp.widgets.tool_offsetview'),
    ('OriginOffsetView', 'QTableView', 'qtvcp.widgets.origin_offsetview'),
    ('MachineLog', 'QTextEdit', 'qtvcp.widgets.machine_log'),
    ('ScreenOptions', 'QWidget', 'qtvcp.widgets.screen_options'),
]
customs = ''.join('<customwidget><class>%s</class><extends>%s</extends><header>%s</header></customwidget>'
                  % c for c in CUSTOM)

ui = ('<?xml version="1.0" encoding="UTF-8"?>'
      '<ui version="4.0"><class>MainWindow</class>'
      + W('QMainWindow', 'MainWindow', FIX(1280, 800) + S('windowTitle', 'Bitcrush Lathe'), None, central)
      + '<customwidgets>%s</customwidgets><resources/><connections/></ui>' % customs)

# pretty print
import xml.dom.minidom
sys.stdout.write(xml.dom.minidom.parseString(ui).toprettyxml(indent=' ', encoding='UTF-8').decode('utf-8'))

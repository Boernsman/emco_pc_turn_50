#!/usr/bin/env python3
"""Desktop wallpaper for the EMCO PC Turn 50 control PC: a retro neon horizon with a
perspective grid floor and the bitcrush logo glowing above the horizon.

    python3 build/branding/gen_wallpaper.py [--size 1920x1080] [--out linuxcnc/emco_pc_turn50_7i76eu/branding] [--no-subtitle]

Needs PyQt5 (same as build/qtvcp/render_preview.py). Everything is drawn procedurally; the only
input is branding/bitcrush_logo.svg. Also writes the two progress-bar images of the Plymouth boot
splash (branding/plymouth/emco-pc-turn50/progress_*.png), which uses the wallpaper as background.
The control PC's screen is 2560x1440; setup.sh --branding picks the wallpaper matching the screen.
"""
import argparse
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt5 import QtCore, QtGui, QtSvg, QtWidgets  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BRANDING = os.path.join(REPO, "linuxcnc", "emco_pc_turn50_7i76eu", "branding")
LOGO = os.path.join(BRANDING, "bitcrush_logo.svg")

SKY_TOP = QtGui.QColor("#0d0221")
SKY_HORIZON = QtGui.QColor("#1b0638")
ORANGE = QtGui.QColor("#ff5f1f")      # logo colour
AMBER = QtGui.QColor("#ffb347")
HOT = QtGui.QColor("#fff1dc")
GRID = QtGui.QColor("#ff4f6d")        # pink-orange grid
GRID_FAR = QtGui.QColor("#7a2bd1")    # grid fades to violet near the horizon
SUBTITLE = QtGui.QColor("#c9b6e8")


def blurred(img, radius):
    """Gaussian blur of a QImage (QGraphicsBlurEffect, rendered offscreen)."""
    scene = QtWidgets.QGraphicsScene()
    item = QtWidgets.QGraphicsPixmapItem(QtGui.QPixmap.fromImage(img))
    fx = QtWidgets.QGraphicsBlurEffect()
    fx.setBlurRadius(radius)
    fx.setBlurHints(QtWidgets.QGraphicsBlurEffect.QualityHint)
    item.setGraphicsEffect(fx)
    scene.addItem(item)
    out = QtGui.QImage(img.size(), QtGui.QImage.Format_ARGB32_Premultiplied)
    out.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(out)
    scene.render(p, QtCore.QRectF(out.rect()), QtCore.QRectF(0, 0, img.width(), img.height()))
    p.end()
    return out


def layer(w, h):
    img = QtGui.QImage(w, h, QtGui.QImage.Format_ARGB32_Premultiplied)
    img.fill(QtCore.Qt.transparent)
    return img


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return QtGui.QColor(int(a.red() + (b.red() - a.red()) * t),
                        int(a.green() + (b.green() - a.green()) * t),
                        int(a.blue() + (b.blue() - a.blue()) * t))


def logo_image(w_px, color):
    r = QtSvg.QSvgRenderer(LOGO)
    vb = r.viewBoxF()
    h_px = int(round(w_px * vb.height() / vb.width()))
    img = layer(w_px, h_px)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    r.render(p)
    p.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)  # recolour, keep alpha
    p.fillRect(img.rect(), color)
    p.end()
    return img


def draw(w, h, subtitle=True):
    s = h / 1080.0                      # scale factor for line widths and sizes
    hy = int(h * 0.62)                  # horizon
    img = QtGui.QImage(w, h, QtGui.QImage.Format_ARGB32_Premultiplied)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)

    # sky
    g = QtGui.QLinearGradient(0, 0, 0, hy)
    g.setColorAt(0.0, SKY_TOP)
    g.setColorAt(0.75, SKY_HORIZON)
    g.setColorAt(0.93, QtGui.QColor("#4a0f3f"))
    g.setColorAt(1.0, QtGui.QColor("#a8321f"))
    p.fillRect(0, 0, w, hy, g)
    # faint stars
    rnd = QtCore.QRandomGenerator(1984)
    for _ in range(int(160 * w / 1920)):
        x, y = rnd.bounded(w), rnd.bounded(int(hy * 0.7))
        a = 40 + rnd.bounded(110)
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(QtGui.QColor(255, 235, 255, a))
        d = (0.8 + rnd.bounded(14) / 10.0) * s
        p.drawEllipse(QtCore.QPointF(x, y), d, d)

    # floor
    g = QtGui.QLinearGradient(0, hy, 0, h)
    g.setColorAt(0.0, QtGui.QColor("#1a0430"))
    g.setColorAt(1.0, QtGui.QColor("#07010f"))
    p.fillRect(0, hy, w, h - hy, g)
    p.end()

    # grid on its own layer so it can glow
    grid = layer(w, h)
    q = QtGui.QPainter(grid)
    q.setRenderHint(QtGui.QPainter.Antialiasing)
    q.setClipRect(0, hy, w, h - hy)
    cx = w / 2.0
    cam = 1.0                            # camera height; floor rows at depth z map to y = hy + k/z
    k = (h - hy) * 1.15
    z = 1.0
    while True:                          # horizontal rows, denser towards the horizon
        y = hy + k * cam / z
        if y < hy + 7 * s:
            break
        t = (y - hy) / (h - hy)
        c = mix(GRID_FAR, GRID, t ** 0.6)
        c.setAlpha(int(255 * min(1.0, t * 2.2) ** 1.4))
        q.setPen(QtGui.QPen(c, max(1.0, 2.2 * s * (0.35 + t))))
        q.drawLine(QtCore.QPointF(0, y), QtCore.QPointF(w, y))
        z += 0.55
    n = 22                               # converging columns
    spread = w * 2.6
    for i in range(-n, n + 1):
        xb = cx + i * spread / (2 * n)
        grad = QtGui.QLinearGradient(0, hy, 0, h)
        c0 = QtGui.QColor(GRID_FAR); c0.setAlpha(0)
        c1 = QtGui.QColor(GRID); c1.setAlpha(235)
        grad.setColorAt(0.0, c0)
        grad.setColorAt(1.0, c1)
        q.setPen(QtGui.QPen(QtGui.QBrush(grad), max(1.0, 1.8 * s)))
        q.drawLine(QtCore.QPointF(cx, hy), QtCore.QPointF(xb, h))
    q.end()

    # horizon glow: a hot line with wide orange haze above and below
    glow = layer(w, h)
    q = QtGui.QPainter(glow)
    for half, col, a in ((150 * s, ORANGE, 70), (55 * s, AMBER, 120), (14 * s, HOT, 220)):
        g = QtGui.QLinearGradient(0, hy - half, 0, hy + half * 0.35)
        c = QtGui.QColor(col); c.setAlpha(0)
        g.setColorAt(0.0, c)
        c = QtGui.QColor(col); c.setAlpha(a)
        g.setColorAt(0.74, c)
        c = QtGui.QColor(col); c.setAlpha(0)
        g.setColorAt(1.0, c)
        q.fillRect(QtCore.QRectF(0, hy - half, w, half * 1.35), g)
    q.setPen(QtGui.QPen(HOT, 2.5 * s))
    q.drawLine(QtCore.QPointF(0, hy), QtCore.QPointF(w, hy))
    q.end()

    # logo with neon glow, centred in the sky; mirrored faintly on the floor
    lw = int(w * 0.40)
    logo = logo_image(lw, ORANGE)
    core = logo_image(lw, QtGui.QColor("#ffd2b8"))
    lx = int((w - lw) / 2)
    ly = int(hy * 0.52 - logo.height() / 2)
    pad = int(90 * s)
    big = layer(lw + 2 * pad, logo.height() + 2 * pad)
    q = QtGui.QPainter(big)
    q.drawImage(pad, pad, logo)
    q.end()
    halo_wide = blurred(big, 60 * s)
    halo_tight = blurred(big, 16 * s)

    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
    p.setCompositionMode(QtGui.QPainter.CompositionMode_Plus)
    p.setOpacity(0.55)
    p.drawImage(0, 0, blurred(grid, 7 * s))
    p.setOpacity(1.0)
    p.drawImage(0, 0, grid)
    p.drawImage(0, 0, glow)
    p.setOpacity(1.0)
    p.drawImage(lx - pad, ly - pad, halo_wide)
    p.setOpacity(0.9)
    p.drawImage(lx - pad, ly - pad, halo_tight)
    p.setCompositionMode(QtGui.QPainter.CompositionMode_SourceOver)
    p.setOpacity(1.0)
    p.drawImage(lx, ly, logo)
    # thin hot core inside the letters gives the neon-tube look
    p.setOpacity(0.12)
    p.drawImage(lx, ly, core)

    # reflection on the floor, squashed and faded
    refl = logo.mirrored(False, True)
    mask = QtGui.QLinearGradient(0, 0, 0, refl.height())
    mask.setColorAt(0.0, QtGui.QColor(0, 0, 0, 120))
    mask.setColorAt(0.6, QtGui.QColor(0, 0, 0, 0))
    rp = QtGui.QPainter(refl)
    rp.setCompositionMode(QtGui.QPainter.CompositionMode_DestinationIn)
    rp.fillRect(refl.rect(), mask)
    rp.end()
    rh = int(refl.height() * 0.55)
    p.setCompositionMode(QtGui.QPainter.CompositionMode_Plus)
    p.setOpacity(0.5)
    p.drawImage(QtCore.QRect(lx, hy + int(10 * s), lw, rh), blurred(refl, 4 * s))

    # machine name under the logo
    if not subtitle:
        p.end()
        return img.convertToFormat(QtGui.QImage.Format_RGB32)
    p.setCompositionMode(QtGui.QPainter.CompositionMode_SourceOver)
    p.setOpacity(1.0)
    f = QtGui.QFont()
    for fam in ("JetBrains Mono", "DejaVu Sans Mono", "Menlo"):
        if fam in QtGui.QFontDatabase().families():
            f.setFamily(fam)
            break
    f.setPixelSize(int(26 * s))
    f.setLetterSpacing(QtGui.QFont.AbsoluteSpacing, 10 * s)
    p.setFont(f)
    p.setPen(SUBTITLE)
    p.drawText(QtCore.QRectF(0, ly + logo.height() + 28 * s, w, 50 * s),
               QtCore.Qt.AlignHCenter | QtCore.Qt.AlignTop, "EMCO PC TURN 50")
    p.end()
    return img.convertToFormat(QtGui.QImage.Format_RGB32)


def write_plymouth_bars(theme_dir):
    """Track and fill of the boot-splash progress bar; the script scales them to size."""
    os.makedirs(theme_dir, exist_ok=True)
    for name, color in (("progress_track.png", QtGui.QColor(255, 95, 31, 60)),
                        ("progress_fill.png", ORANGE)):
        img = QtGui.QImage(4, 4, QtGui.QImage.Format_ARGB32)
        img.fill(color)
        img.save(os.path.join(theme_dir, name))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--out", default=BRANDING)
    ap.add_argument("--no-subtitle", action="store_true", help='leave out "EMCO PC TURN 50" under the logo')
    a = ap.parse_args()
    w, h = (int(v) for v in a.size.lower().split("x"))
    app = QtWidgets.QApplication(sys.argv[:1])  # noqa: F841 (must stay alive)
    img = draw(w, h, subtitle=not a.no_subtitle)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "wallpaper_%dx%d%s.png" % (w, h, "_plain" if a.no_subtitle else ""))
    if not img.save(path):
        sys.exit("could not write " + path)
    print(path)
    write_plymouth_bars(os.path.join(BRANDING, "plymouth", "emco-pc-turn50"))


if __name__ == "__main__":
    main()

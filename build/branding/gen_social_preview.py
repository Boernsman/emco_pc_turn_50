#!/usr/bin/env python3
"""Social preview image for the GitHub repository (1280 x 640, shown when the link is shared).

    python3 build/branding/gen_social_preview.py      # writes docs/images/social_preview.png

Needs PyQt5 (as gen_wallpaper.py). Combines the screen preview (docs/images/bitcrush_lathe_preview.png),
the X9A000 keyboard drawing (emco_keyboards/drawings/emco_x9a000.svg) and the bitcrush logo. Upload it in
the repository settings: Settings -> General -> Social preview.
"""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt5 import QtCore, QtGui, QtSvg, QtWidgets  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCREEN = os.path.join(REPO, "docs", "images", "bitcrush_lathe_preview.png")
KEYBOARD = os.path.join(REPO, "emco_keyboards", "drawings", "emco_x9a000.svg")
LOGO = os.path.join(REPO, "linuxcnc", "emco_pc_turn50_7i76eu", "branding", "bitcrush_logo.svg")
OUT = os.path.join(REPO, "docs", "images", "social_preview.png")

W, H = 1280, 640
BG_TOP = QtGui.QColor("#0d0221")
BG_BOTTOM = QtGui.QColor("#1b0638")
ORANGE = QtGui.QColor("#ff5f1f")
TEXT = QtGui.QColor("#f2eefa")
SUB = QtGui.QColor("#c9b6e8")


def font(size, weight=QtGui.QFont.Bold):
    f = QtGui.QFont()
    for fam in ("Inter", "Helvetica Neue", "Helvetica", "DejaVu Sans"):
        if fam in QtGui.QFontDatabase().families():
            f.setFamily(fam)
            break
    f.setPixelSize(size)
    f.setWeight(weight)
    return f


def framed(p, img_rect, draw):
    """card with a soft orange edge; draw(rect) paints the content inside"""
    p.setPen(QtCore.Qt.NoPen)
    p.setBrush(QtGui.QColor(255, 95, 31, 60))
    p.drawRoundedRect(img_rect.adjusted(-4, -4, 4, 4), 12, 12)
    path = QtGui.QPainterPath()
    path.addRoundedRect(QtCore.QRectF(img_rect), 9, 9)
    p.save()
    p.setClipPath(path)
    draw(img_rect)
    p.restore()


def main():
    app = QtWidgets.QApplication(sys.argv[:1])  # noqa: F841
    img = QtGui.QImage(W, H, QtGui.QImage.Format_ARGB32_Premultiplied)
    p = QtGui.QPainter(img)
    p.setRenderHints(QtGui.QPainter.Antialiasing | QtGui.QPainter.SmoothPixmapTransform | QtGui.QPainter.TextAntialiasing)
    g = QtGui.QLinearGradient(0, 0, 0, H)
    g.setColorAt(0, BG_TOP)
    g.setColorAt(1, BG_BOTTOM)
    p.fillRect(0, 0, W, H, g)
    # orange horizon line as in the wallpaper
    p.fillRect(0, H - 6, W, 6, ORANGE)

    # title block
    QtSvg.QSvgRenderer(LOGO).render(p, QtCore.QRectF(56, 44, 150, 150 * 101.46 / 285.65))
    p.setPen(TEXT)
    p.setFont(font(50))
    p.drawText(QtCore.QRectF(56, 106, W - 112, 64), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter,
               "EMCO PC Turn 50 → LinuxCNC")
    p.setPen(SUB)
    sub = "Mesa 7I76EU retrofit · complete schematic · touch screen · open EMCO X9A000 / X9B000 keyboard drivers"
    size = 23
    while QtGui.QFontMetrics(font(size, QtGui.QFont.Normal)).horizontalAdvance(sub) > W - 112 and size > 14:
        size -= 1                                   # shrink until it fits the width
    p.setFont(font(size, QtGui.QFont.Normal))
    p.drawText(QtCore.QRectF(56, 170, W - 112, 34), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, sub)

    # screen preview (left) and keyboard drawing (right)
    top = 236
    left = QtCore.QRect(56, top, 560, 350)           # 1280x800 screen -> 560x350
    framed(p, left, lambda r: p.drawImage(QtCore.QRectF(r), QtGui.QImage(SCREEN)))
    kb = QtSvg.QSvgRenderer(KEYBOARD)
    vb = kb.viewBoxF()
    kw = W - 56 - 652
    kh = kw * vb.height() / vb.width()
    right = QtCore.QRect(652, top + int((350 - kh) / 2), kw, int(kh))
    framed(p, right, lambda r: kb.render(p, QtCore.QRectF(r)))
    p.setPen(SUB)
    p.setFont(font(15, QtGui.QFont.Normal))
    p.drawText(QtCore.QRectF(56, top + 358, 560, 24), QtCore.Qt.AlignLeft, "bitcrush_lathe QtVCP screen")
    p.drawText(QtCore.QRectF(652, right.bottom() + 8, kw, 24), QtCore.Qt.AlignLeft,
               "EMCO X9A000 keyboard: every key mapped (RS-485)")
    p.end()
    if not img.convertToFormat(QtGui.QImage.Format_RGB32).save(OUT):
        sys.exit("could not write " + OUT)
    print(OUT)


if __name__ == "__main__":
    main()

"""Reusable original SVG-based Qt icons; no font glyph dependency.

All source SVGs are stored in assets/ui_icons. QtSvg paints at native target
resolution to avoid missing-glyph boxes on Windows.
"""
from pathlib import Path
from xml.sax.saxutils import escape
from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer

_ICON_DIR = Path(__file__).resolve().parents[2] / 'assets' / 'ui_icons'


def svg_icon(name, color='#FFFFFF', size=24):
    if not name.replace('-', '').isalnum():
        raise ValueError('Invalid icon name')
    path = _ICON_DIR / (name + '.svg')
    xml = path.read_text(encoding='utf-8').replace('currentColor', escape(color))
    renderer = QSvgRenderer(QByteArray(xml.encode('utf-8')))
    if not renderer.isValid():
        raise ValueError('Invalid SVG icon: ' + name)
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    try:
        renderer.render(painter)
    finally:
        painter.end()
    return QIcon(pixmap)

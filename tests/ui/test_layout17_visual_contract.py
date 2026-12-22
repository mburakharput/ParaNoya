"""Lightweight structural checks for the approved SVG dashboard design.

These intentionally avoid importing Qt, so they can run before Windows
visual acceptance; they are NOT a substitute for PySide6 screenshot tests.
"""
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parents[2]
SOURCE=(ROOT/'ailefinans.py').read_text(encoding='utf-8')

class Layout17VisualContract(unittest.TestCase):
    def test_all_12_navigation_destinations_use_svg(self):
        names=re.findall(r"\(\d+, '[^']+', '([a-z-]+)'\)", SOURCE[SOURCE.index('nav_groups = ['):SOURCE.index('self.nav_map = {}')])
        self.assertEqual(len(names),12)
        for name in names:
            self.assertTrue((ROOT/'assets'/'ui_icons'/f'{name}.svg').is_file(), name)

    def test_svg_icons_are_well_formed(self):
        for f in (ROOT/'assets'/'ui_icons').glob('*.svg'):
            ElementTree.parse(f)

    def test_financial_cards_have_tile_backgrounds(self):
        self.assertIn("emblem_tile.setObjectName('overviewEmblemTile')",SOURCE)
        self.assertIn('QFrame#overviewEmblemTile[tone=', SOURCE)

    def test_actual_trend_renders_line_paths(self):
        method=SOURCE[SOURCE.index('    def _trend(self,p,items):'):SOURCE.index('class InlineDialog')]
        self.assertIn('p.drawPath(path)',method)
        self.assertIn("'Gelir'",method)
        self.assertIn("'Gider'",method)

    def test_dashboard_keeps_five_kpis(self):
        for name in ('Hesap Bakiyesi','Toplam Kart Borcu','Toplam Gelir','Toplam Gider','Gelir - Gider Farkı'):
            self.assertIn(f"'{name}'",SOURCE)

    def test_icon_painter_is_vector_based(self):
        icon_source=(ROOT/'src/ui/ui_icons.py').read_text(encoding='utf-8')
        self.assertIn('QSvgRenderer',icon_source)
        self.assertIn('renderer.render(painter)',icon_source)

if __name__=='__main__':unittest.main()

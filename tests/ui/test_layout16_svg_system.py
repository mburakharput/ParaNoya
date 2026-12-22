"""Source-level checks for the approved SVG icon treatment.

These are not substitutes for Qt/Windows visual acceptance tests.
"""
import ast
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
SOURCE = (ROOT / 'ailefinans.py').read_text(encoding='utf-8')


class ModernIconStructureTests(unittest.TestCase):
    def test_sources_parse(self):
        ast.parse(SOURCE)
        ast.parse((ROOT / 'src/ui/ui_icons.py').read_text(encoding='utf-8'))

    def test_all_svg_assets_are_valid(self):
        svg = list((ROOT / 'assets' / 'ui_icons').glob('*.svg'))
        self.assertGreaterEqual(len(svg), 22)
        for asset in svg:
            content = asset.read_text(encoding='utf-8')
            self.assertIn('viewBox="0 0 24 24"', content)
            ElementTree.fromstring(content)

    def test_sidebar_uses_icons_and_no_font_symbol_labels(self):
        self.assertIn('for page_index, label, icon_name in entries:', SOURCE)
        self.assertIn('btn.setIcon(svg_icon(icon_name', SOURCE)
        self.assertIn("button.setIcon(svg_icon(self.nav_icon_names[page_index]", SOURCE)
        for label in ['Genel Bakış', 'Banka Hesapları', 'Akıllı Belge Merkezi']:
            self.assertIn(label, SOURCE)

    def test_cards_have_svg_emblems(self):
        self.assertIn('symbols = [\'wallet\', \'credit-card\', \'chart-up\', \'chart-down\', \'balance\']', SOURCE)
        self.assertIn('emblem.setPixmap(svg_icon(', SOURCE)
        self.assertIn('columns = 5 if width >= 1000', SOURCE)

    def test_live_data_not_replaced_with_demo_charts(self):
        self.assertIn('income, expense, balance = summary(self.db, pid)', SOURCE)
        self.assertIn('self.trend_chart.set_values(', SOURCE)

    def test_quick_actions_keep_callback_wiring(self):
        self.assertIn("('İşlem Ekle', 'plus', self.create_transaction)", SOURCE)
        self.assertIn("('Transfer', 'transfer', self.create_transfer)", SOURCE)
        self.assertIn('b.clicked.connect(cb)', SOURCE)

    def test_windows_bundle_has_icons(self):
        spec = (ROOT / 'ParaNoya.spec').read_text(encoding='utf-8')
        self.assertIn("(str(root / 'assets' / 'ui_icons'), 'assets/ui_icons')", spec)


if __name__ == '__main__':
    unittest.main()

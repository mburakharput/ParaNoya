"""Structural regression checks for adaptive sidebar and dashboard layout.

Pure-source checks intentionally run without the Windows-only PySide6 dependency.
They do not replace live high-DPI GUI testing.
"""
from pathlib import Path
import unittest

SOURCE = (Path(__file__).resolve().parents[2] / 'ailefinans.py').read_text(encoding='utf-8')

class AdaptiveLayoutStructureTests(unittest.TestCase):
    def test_sidebar_uses_available_viewport_instead_of_fixed_density_sizes(self):
        self.assertIn('self.menu_scroll.viewport().height()',SOURCE)
        self.assertRegex(SOURCE,r'row_height\s*=\s*max\(\d+,\s*min\(\d+,\s*int\(suggested\)\)\)')
        self.assertIn('button.setFixedHeight(row_height)',SOURCE)

    def test_wide_dashboard_reflows_five_cards(self):
        self.assertIn('columns = 5 if width >= 1000',SOURCE)
        self.assertIn('grid.addWidget(card, 0, idx)',SOURCE)
        self.assertIn('self.overview_cards.append(box)',SOURCE)

    def test_mid_width_cards_are_not_unequally_stretched(self):
        self.assertIn('grid.addWidget(card, 1, (idx-3)*2+1, 1, 2)',SOURCE)

    def test_empty_chart_area_is_bounded(self):
        self.assertIn('has_chart_data = any(',SOURCE)
        self.assertRegex(SOURCE,r'if has_chart_data else \(\d+ if compact else \d+\)')

    def test_all_navigation_destinations_preserved(self):
        self.assertIn('self.page_titles = [',SOURCE)
        self.assertIn("(11, 'Ürünler / Garantiler', 'box')",SOURCE)
        self.assertIn('self.sidebar_theme_button',SOURCE)

if __name__ == '__main__':
    unittest.main()

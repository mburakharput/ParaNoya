"""Regression guards for the approved ParaNoya dashboard sketch.

These inspect source composition only. Windows GUI geometry and high DPI
screenshots are separately required for final UI acceptance.
"""
import ast
import unittest
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[2] / 'ailefinans.py').read_text(encoding='utf-8')


class ApprovedDashboardStructureTests(unittest.TestCase):
    def test_python_parses(self):
        ast.parse(SOURCE)

    def test_navigation_has_three_readable_groups_and_all_pages(self):
        for group in ("'GENEL'", "'ÖDEMELER VE AİLE'", "'YÖNETİM'"):
            self.assertIn(group, SOURCE)
        self.assertEqual(SOURCE.count('self.nav_map[page_index] = btn'), 1)
        self.assertRegex(SOURCE,r'row_height\s*=\s*max\(\d+,\s*min\(\d+,\s*int\(suggested\)\)\)')
        self.assertIn('sidebar.setFixedWidth(294)', SOURCE)

    def test_balances_are_five_equal_cards_on_wide_screen(self):
        self.assertIn('columns = 5 if width >= 1000', SOURCE)
        self.assertIn('grid.addWidget(card, 0, idx)', SOURCE)
        self.assertIn('grid.setColumnStretch(c, 0)', SOURCE)
        self.assertIn('grid.setColumnStretch(c, 1)', SOURCE)
        self.assertIn('self.overview_cards.append(box)', SOURCE)
        self.assertNotIn('grid.addWidget(card, idx, 0)', SOURCE.split('if columns == 5:')[1].split('elif columns == 3:')[0])

    def test_compact_quick_actions_and_tabbed_charts(self):
        self.assertRegex(SOURCE, r'quick_box\.setMaximumHeight\((75|77)\)')
        self.assertIn('quick_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)', SOURCE)
        for name in ("'Grafikler'", "'Son İşlemler'", "'Yaklaşan Ödemeler'"):
            self.assertIn(name, SOURCE)

    def test_no_fake_financial_data_added(self):
        self.assertIn('income, expense, balance = summary(self.db, pid)', SOURCE)
        self.assertIn('has_chart_data = any(', SOURCE)


if __name__ == '__main__':
    unittest.main()

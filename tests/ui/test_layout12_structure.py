"""Layout regression checks without touching a real finance database.

Actual Qt geometry checks must still be run on Windows with PySide6 installed.
"""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
SOURCE=(ROOT/'ailefinans.py').read_text(encoding='utf-8')

class LayoutStructureTests(unittest.TestCase):
    def test_valid_python(self):
        ast.parse(SOURCE)

    def test_dashboard_has_no_outer_scroll(self):
        self.assertIn('self.stack.addWidget(self.dashboard)', SOURCE)
        self.assertNotIn('self.stack.addWidget(dashboard_scroll)', SOURCE)

    def test_three_dashboard_tabs_and_tables(self):
        self.assertIn("dashboard_tabs.addTab(chart_page, svg_icon('chart'", SOURCE)
        self.assertIn("dashboard_tabs.addTab(recent_page, svg_icon('list'", SOURCE)
        self.assertIn("dashboard_tabs.addTab(due_page, svg_icon('calendar'", SOURCE)
        self.assertIn('self.dashboard_due=self.make_table', SOURCE)
        self.assertIn('self.recent=self.make_table', SOURCE)

    def test_sidebar_density_includes_all_12_navigation_buttons(self):
        self.assertIn("self.nav_map[page_index] = btn", SOURCE)
        self.assertIn('for button in self.nav_map.values():',SOURCE)
        self.assertIn('heading.setVisible(not small)',SOURCE)
        self.assertIn('button.setFixedHeight(row_height)', SOURCE)

    def test_short_pages_are_not_forced_to_old_minimum_height(self):
        self.assertIn('layout.setContentsMargins(10,8,10,8)',SOURCE)
        self.assertIn('layout.setSpacing(7)',SOURCE)
        self.assertIn('scroll.setWidgetResizable(True)',SOURCE)

    def test_twelve_persistent_pages(self):
        lines=[line.strip() for line in SOURCE.splitlines() if 'self.stack.addWidget(' in line]
        fixed=[line for line in lines if 'self.stack.addWidget(d)' not in line]
        self.assertEqual(len(fixed),12, fixed)

if __name__=='__main__':unittest.main()

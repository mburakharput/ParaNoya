"""Source-level guards for the unified button footprint and credit-card tabs.

These checks do not replace a real PySide6 Windows layout acceptance test.
"""
from pathlib import Path
import ast
import unittest

SOURCE = (Path(__file__).resolve().parents[2] / 'ailefinans.py').read_text(encoding='utf-8')


class Layout18Tests(unittest.TestCase):
    def test_source_parses(self):
        ast.parse(SOURCE)

    def test_credit_screen_uses_two_tabs(self):
        self.assertIn("card_tabs.addTab(cards_list_page, 'Kartlarım ve Ayrıntılar')", SOURCE)
        self.assertIn("card_tabs.addTab(due_page, 'Yaklaşan Taksitler')", SOURCE)

    def test_card_table_and_details_remain_in_first_tab(self):
        self.assertIn('card_list_layout.addWidget(self.card_table,1)', SOURCE)
        self.assertIn('card_list_layout.addWidget(self.card_details)', SOURCE)

    def test_due_table_is_separate(self):
        self.assertIn('due_layout.addWidget(self.due_table,1)', SOURCE)

    def test_all_constructed_content_buttons_get_consistent_height(self):
        self.assertIn('self._standardize_action_buttons()', SOURCE)
        self.assertIn('button.setFixedHeight(40)', SOURCE)
        self.assertIn("button.setProperty('uiAction', True)", SOURCE)

    def test_sidebar_navigation_is_exempt(self):
        self.assertIn("if inside_sidebar or button.property('nav'):", SOURCE)

    def test_theme_styles_buttons_and_credit_tabs(self):
        self.assertIn("QPushButton[uiAction='true']", SOURCE)
        self.assertIn('QTabWidget#creditCardWorkspaceTabs QTabBar::tab:selected', SOURCE)


if __name__ == '__main__':
    unittest.main()

"""Static source regression tests for Round 19 UI consistency.

No Qt runtime is required; actual rendering still needs Windows verification.
"""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[2]
CODE = (BASE / 'ailefinans.py').read_text(encoding='utf-8')


class ScrollbarAndPlusChecks(unittest.TestCase):
    def test_scrollbars_have_one_global_style(self):
        for selector in ('QScrollBar:vertical', 'QScrollBar:horizontal',
                         'QScrollBar::handle:vertical', 'QScrollBar::handle:horizontal',
                         'QScrollBar::add-line:vertical', 'QScrollBar::sub-line:horizontal'):
            self.assertIn(selector, CODE)
        self.assertNotIn("QScrollArea[contentPageScroll='true'] QScrollBar:vertical", CODE)

    def test_primary_icon_contrast(self):
        self.assertIn("'accountPrimaryAction', 'compactRecurringSave'", CODE)
        self.assertIn("color = '#FFFFFF'", CODE)
        self.assertIn('self._refresh_action_icon(button)', CODE)

    def test_all_existing_plus_buttons_use_normalizable_prefix(self):
        plus_buttons = re.findall(r"QPushButton\('([^']*[＋+][^']*)'\)", CODE)
        self.assertGreaterEqual(len(plus_buttons), 8)
        self.assertTrue(all(t.startswith(('＋ ', '+ ')) for t in plus_buttons), plus_buttons)
        self.assertIn("'＋': 'plus'", CODE)
        self.assertIn("'+': 'plus'", CODE)

    def test_plus_svg_exists_and_is_valid(self):
        icon = BASE / 'assets' / 'ui_icons' / 'plus.svg'
        root = ET.parse(icon).getroot()
        self.assertEqual(root.tag.split('}')[-1], 'svg')
        self.assertIn('currentColor', icon.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()

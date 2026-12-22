"""Static structure checks; no Qt installation or personal data needed."""
from pathlib import Path
import ast
import unittest

SOURCE=(Path(__file__).resolve().parents[2] / 'ailefinans.py').read_text(encoding='utf-8')

class ResponsiveSourceTests(unittest.TestCase):
    def test_main_pages_use_compact_workspace_or_overflow_scroll(self):
        ast.parse(SOURCE)
        self.assertEqual(SOURCE.count('self.stack.addWidget(self._scroll_content_page('),9)
        self.assertIn('self.stack.addWidget(documents_page)',SOURCE)
        self.assertIn('self.document_tabs=QTabWidget()',SOURCE)
        self.assertIn('self.stack.addWidget(self.dashboard)',SOURCE)
        self.assertNotIn('self.stack.addWidget(dashboard_scroll)',SOURCE)
        self.assertIn('self.stack.addWidget(recurring_scroll)',SOURCE)

    def test_content_minimum_height_is_computed(self):
        self.assertIn('layout.setSizeConstraint(QVBoxLayout.SizeConstraint.SetMinimumSize)',SOURCE)
        self.assertNotIn('page.setMinimumHeight(minimum_height)',SOURCE)
        self.assertNotIn('recurring_page.setMinimumHeight(930)',SOURCE)
        self.assertNotIn('entry.setMinimumHeight(425)',SOURCE)

    def test_short_windows_can_scroll_and_table_wheel_is_forwarded(self):
        self.assertIn('ScrollFriendlyTable(QTableWidget)',SOURCE)
        self.assertIn('event.ignore()',SOURCE)
        self.assertIn("scroll.setProperty('contentPageScroll', True)",SOURCE)
        self.assertIn('scroll.setMinimumSize(0, 0)',SOURCE)
        self.assertIn('page.verticalScrollBar().setValue(0)',SOURCE)

    def test_recurring_form_is_two_column_and_three_rows(self):
        self.assertIn('paired_fields=[',SOURCE)
        self.assertIn('entry_form.addWidget(widget,row,side*2+1)',SOURCE)
        self.assertIn('entry_form.addWidget(save_rec,3,0,1,4)',SOURCE)

    def test_document_workspaces_not_stacked_vertically(self):
        for label in ("'Belgeler'","'Önizleme ve Bağlantılar'","'Yükleme ve Yedek'"):
            self.assertIn(label,SOURCE)
        self.assertIn('archive_layout.addWidget(self.doc_table,1)',SOURCE)
        self.assertIn('preview_layout.addWidget(self.doc_preview,1)',SOURCE)

    def test_document_filters_are_two_columns(self):
        self.assertIn('archive_tools.addWidget(self.doc_filter,0,0,1,2)',SOURCE)
        self.assertIn('archive_tools.addWidget(self.doc_link_filter,2,0)',SOURCE)
        self.assertIn('archive_tools.addWidget(export_button,2,1)',SOURCE)

if __name__=='__main__':unittest.main()

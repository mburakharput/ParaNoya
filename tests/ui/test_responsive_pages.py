"""Offscreen UI acceptance checks; runs only when PySide6 is available.

Use: QT_QPA_PLATFORM=offscreen python -m unittest test_responsive_pages -v
No real user data: the tests instantiate synthetic QWidgets only.
"""
import os
import unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

try:
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QScrollArea, QVBoxLayout, QWidget, QLabel, QLineEdit
    import ailefinans
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, 'PySide6 or other UI dependencies not installed')
class ResponsivePagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_all_form_pages_scroll_on_small_viewport(self):
        for width, height in ((620, 250), (900, 600), (1100, 800)):
            with self.subTest(size=(width, height)):
                page = QWidget()
                layout = QVBoxLayout(page)
                controls = []
                for index in range(20):
                    line = QLineEdit(f'Satır {index}')
                    line.setMinimumHeight(42)
                    controls.append(line)
                    layout.addWidget(QLabel('Alan'))
                    layout.addWidget(line)
                scroll = ailefinans.App._scroll_content_page(page, 'testScroll', 940)
                scroll.resize(width, height)
                scroll.show()
                self.app.processEvents()
                self.assertGreater(scroll.verticalScrollBar().maximum(), 0)
                self.assertEqual(scroll.horizontalScrollBar().maximum(), 0)
                self.assertTrue(all(w.height() >= 42 for w in controls))
                scroll.verticalScrollBar().setValue(scroll.verticalScrollBar().maximum())
                self.app.processEvents()
                self.assertTrue(controls[-1].geometry().bottom() <= page.height())
                scroll.close()

    def test_scroll_allows_full_height_without_forcing_old_940px_minimum(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel('Tek satır'))
        scroll = ailefinans.App._scroll_content_page(page, 'testShortScroll', 940)
        scroll.resize(600, 700)
        scroll.show()
        self.app.processEvents()
        self.assertEqual(scroll.verticalScrollBar().maximum(), 0)
        scroll.close()

if __name__ == '__main__':
    unittest.main()

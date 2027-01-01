"""Isolated OCR controls; does not require Tesseract or GUI libraries."""
import unittest
from unittest.mock import patch
from src.documents.document_ocr import OCRCancelled, _check_cancel, available_languages

class OCRSafetyTests(unittest.TestCase):
    def test_cancel_is_distinct_from_document_error(self):
        with self.assertRaises(OCRCancelled):
            _check_cancel(lambda: True)
        _check_cancel(lambda: False)
        _check_cancel(None)

    def test_missing_executable_reports_actionable_reason(self):
        with patch('src.documents.document_ocr.shutil.which', return_value=None):
            ready, reason=available_languages()
            self.assertFalse(ready)
            self.assertIn('Tesseract', reason)

    def test_missing_language_is_not_silent(self):
        class Result:
            returncode=0
            stdout=b'List of available languages (1):\neng\n'
        with patch('src.documents.document_ocr.shutil.which', return_value='/fake/tesseract'):
            with patch('src.documents.document_ocr.subprocess.run', return_value=Result()):
                ready,reason=available_languages()
                self.assertFalse(ready)
                self.assertIn('tur',reason)

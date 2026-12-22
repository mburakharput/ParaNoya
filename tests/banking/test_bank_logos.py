import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from src.banking.bank_logo_manager import logo_path, fetch_logos, LOGO_IDS

class LogoTests(unittest.TestCase):
    def test_explicit_aliases(self):
        self.assertEqual(LOGO_IDS['Garanti BBVA'], 'garanti')
        self.assertEqual(LOGO_IDS['Ziraat Katılım'], 'ziraatkatilim')
        self.assertNotEqual(LOGO_IDS['Ziraat Bankası'], LOGO_IDS['Ziraat Katılım'])
    def test_cancelled_download_does_not_access_network(self):
        with tempfile.TemporaryDirectory() as d:
            with patch('urllib.request.urlopen', side_effect=AssertionError('Unexpected network')):
                self.assertEqual(fetch_logos(d,cancelled=lambda:True),(0,0,[]))
    def test_missing_uses_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(logo_path('Ziraat Dinamik', d).name,'ziraatdinamik.png')
            self.assertIsNone(logo_path('Garanti BBVA', d))
            (Path(d)/'garanti.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
            self.assertEqual(logo_path('Garanti BBVA', d).name, 'garanti.svg')
    def test_existing_logos_do_not_download(self):
        with tempfile.TemporaryDirectory() as d:
            for slug in set(v for v in LOGO_IDS.values() if v):
                (Path(d)/(slug+'.svg')).write_text('<svg/>')
            with patch('urllib.request.urlopen', side_effect=AssertionError('Unexpected network')):
                downloaded,present,errors=fetch_logos(d)
            self.assertEqual(downloaded,0)
            self.assertEqual(len(errors),0)
            self.assertEqual(present,len(set(v for v in LOGO_IDS.values() if v)))



# Consolidated regression coverage originally in test_logo_autoupdate.py
import tempfile
import unittest
from pathlib import Path
from src.banking.bank_logo_manager import missing_logos, LOGO_IDS

class TestLogoAutoUpdate(unittest.TestCase):
    def test_missing_without_existing(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(len(missing_logos(td)),len(set(x for x in LOGO_IDS.values() if x)))
    def test_partial_cache(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'garanti.svg';p.write_text('<svg/>')
            self.assertNotIn('garanti',missing_logos(td))
            self.assertIn('akbank',missing_logos(td))

if __name__=='__main__': unittest.main()

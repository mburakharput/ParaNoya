import unittest
import tempfile
import json
from pathlib import Path
from src.banking.card_catalog import load_catalog,search_catalog

class CatalogTests(unittest.TestCase):
 def test_search(self):
  items=load_catalog()
  matches=search_catalog(items,'platinum diji','Garanti BBVA')
  self.assertEqual(len(matches),1)
  self.assertTrue(matches[0]['verified'])
 def test_custom(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'extra.json'
   p.write_text(json.dumps([{'bank':'Örnek Banka','card':'Özel Kart'}]),encoding='utf-8')
   self.assertEqual(len(search_catalog(load_catalog(p),'Özel Kart')),1)
 def test_no_automatic_verification(self):
  self.assertFalse(search_catalog(load_catalog(),'Axess')[0]['verified'])



# Consolidated regression coverage originally in test_v051.py
import unittest
from src.banking.card_catalog import load_catalog, search_catalog

class CatalogNewBanksTests(unittest.TestCase):
    def test_requested_banks_are_listed(self):
        data=load_catalog()
        banks={item['bank'] for item in data}
        for bank in ['Fibabanka','Ziraat Katılım','Ziraat Dinamik','Odeabank','Burgan Bank']:
            self.assertIn(bank,banks)
            self.assertTrue(search_catalog(data,bank=bank))

if __name__=='__main__':unittest.main()

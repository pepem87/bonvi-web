"""Regresión de clasificación de familias Sowy a categorías web actuales."""
import json
import re
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OVERRIDES=json.loads((ROOT/'scripts/catalog_family_overrides.json').read_text())
FAMILIES=json.loads((ROOT/'scripts/catalog_family_map.json').read_text())
HTML=(ROOT/'catalogo/index.html').read_text()
PRODUCTS=json.loads(re.search(r'const products=(\[.*?\]);\s*(?=const aliases=)',HTML,re.S)[1])


def slug(value):
    import unicodedata
    return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',str(value)).encode('ascii','ignore').decode().lower()).strip('-')


class ApprovedFamilyMapping(unittest.TestCase):
    def test_newly_approved_families(self):
        for family,expected in {
            'WHISKYS IRLANDA ( PEDI POR UNIDAD )':'WHISKYS',
            'FINCA FLICHMAN':'VINOS',
            'KARIN MUSSI':'VINOS',
            'OTRONIA':'VINOS',
        }.items():
            with self.subTest(family=family):
                self.assertEqual(OVERRIDES[family],expected)
                self.assertIn(expected,{p['categoria'] for p in PRODUCTS})

    def test_catalogue_does_not_change(self):
        marker=json.loads((ROOT/'catalogo/version-l7.json').read_text())
        self.assertEqual(len(PRODUCTS),marker['publicables'])
        self.assertEqual(len({p['codigo'] for p in PRODUCTS}),marker['publicables'])

if __name__=='__main__':
    unittest.main()

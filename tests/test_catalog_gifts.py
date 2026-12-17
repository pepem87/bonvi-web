"""Comprobaciones de datos del filtro de regalos de BON VI."""
import json
import re
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
INDEX=(ROOT/"catalogo/index.html").read_text(encoding="utf-8")
CATALOG=json.loads(re.search(r"const products=(\[.*?\]);\s*(?=const aliases=)",INDEX,re.S)[1])
GIFT_SOURCE=json.loads((ROOT/"scripts/catalog_gift_presentations.json").read_text())
EMBEDDED=json.loads(re.search(r"const giftCatalog=(\{.*?\});\s*const \$=",INDEX,re.S)[1])
VERSION=json.loads((ROOT/"catalogo/version-l7.json").read_text())

class GiftCatalogTests(unittest.TestCase):
    def test_no_product_changed_or_added(self):
        self.assertEqual(len(CATALOG), VERSION["publicables"])
        self.assertEqual(len(CATALOG),len({p["codigo"] for p in CATALOG}))
        self.assertGreaterEqual(VERSION["l7"],23)

    def test_only_audited_special_presentations_are_tagged(self):
        expected={sku:{"nota":info["nota"]} for sku,info in GIFT_SOURCE["estuches"].items()}
        self.assertEqual(expected,EMBEDDED)
        self.assertGreaterEqual(len(expected),40)
        self.assertGreater(len(set(expected)&{p["codigo"] for p in CATALOG}),0)  # bajas futuras no invalidan el historial
        self.assertTrue(all("fuente" in info for info in GIFT_SOURCE["estuches"].values()))

    def test_shipping_cases_not_mistaken_as_gift_boxes(self):
        # Caja x3 sin constancia de estuche no es un estuche garantizado.
        for code in ("2263","2438","2257"):
            self.assertNotIn(code,EMBEDDED)
        # Estuche 3/4 de bodega confirmado.
        for code in ("2593","2594","2597","2598","2317","2318","2316"):
            self.assertIn(code,EMBEDDED)

    def test_existing_features_and_weekly_sync_are_preserved(self):
        self.assertIn('const haystack=norm([p.codigo,p.nombre,p.marca].join(" "));',INDEX)
        self.assertIn("const perPage=80;",INDEX)
        self.assertIn("catalogo-personas.pdf",INDEX)
        self.assertIn("p.tipo===\"bulto\"",INDEX)
        self.assertIn("matchCat(p.categoria,cat)",INDEX)
        self.assertIn('data-gift="estuches"',INDEX)
        self.assertIn('data-gift="regalos"',INDEX)
        generator=(ROOT/"scripts/sync_catalog.py").read_text()
        self.assertIn("updated=one(RX,",generator)
        self.assertIn("index_data=json.dumps(products,",generator)
        self.assertIn("const products=",generator)

if __name__=="__main__":
    unittest.main()

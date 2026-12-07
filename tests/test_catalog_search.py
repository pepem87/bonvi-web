"""Controles de regresión del buscador público BON VI (sin datos privados)."""
from pathlib import Path
import json
import re
import unicodedata
import unittest

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "catalogo/index.html").read_text(encoding="utf-8")
PRODUCTS = json.loads(re.search(r"const products=(\[.*?\]);\s*(?=const aliases=)", HTML, re.S).group(1))
ALIASES = json.loads(re.search(r"const aliases=(\{.*?\});\s*const chipIcons=", HTML, re.S).group(1))


def norm(value):
    return "".join(c for c in unicodedata.normalize("NFD", str(value or "")) if not unicodedata.combining(c)).lower()


def search(term):
    query = norm(term.strip())
    alias = ALIASES.get(query)
    return [p for p in PRODUCTS if (
        query in norm(" ".join(str(p.get(field, "")) for field in ("codigo", "nombre", "marca")))
        or (alias and p["categoria"] == alias)
    )]


class CatalogSearchTests(unittest.TestCase):
    def test_search_only_name_brand_code(self):
        # Esta es la expresión literal que ejecuta la web, no una regla paralela.
        self.assertIn('const haystack=norm([p.codigo,p.nombre,p.marca].join(" "));', HTML)
        self.assertIn('const textMatch=!q||haystack.includes(q)||(alias&&p.categoria===alias);', HTML)
        self.assertNotIn('norm([p.codigo,p.nombre,p.familia,p.presentacion,p.categoria,p.marca].join(" "))', HTML)

    def test_catena_does_not_return_unrelated_wines_by_family(self):
        matched = search("Catena")
        expected = [
            p for p in PRODUCTS if "catena" in norm(str(p["nombre"])+" "+str(p["marca"]))
        ]
        self.assertEqual([p["codigo"] for p in matched], [p["codigo"] for p in expected])
        self.assertGreater(len(matched), 0)
        # Una familia del proveedor con «Catena» no basta para una coincidencia.
        family_only = [
            p for p in PRODUCTS if "catena" in norm(p["familia"])
            and "catena" not in norm(str(p["nombre"])+" "+str(p["marca"]))
        ]
        self.assertGreater(len(family_only), 0)
        self.assertTrue(all(p["codigo"] not in {r["codigo"] for r in matched} for p in family_only))

    def test_code_case_accents_and_nonexistent(self):
        first = PRODUCTS[0]
        self.assertIn(first["codigo"], {p["codigo"] for p in search(first["codigo"])})
        self.assertEqual([p["codigo"] for p in search("CATENA")],
                         [p["codigo"] for p in search("catena")])
        self.assertEqual(search("producto_que_no_existe_xyz_987654"), [])

    def test_category_shortcuts_and_filters_remain_present(self):
        self.assertEqual(ALIASES["vino"], "VINOS")
        self.assertEqual(len(search("vino")) >= sum(p["categoria"] == "VINOS" for p in PRODUCTS), True)
        for element in ('const perPage=80;', 'function paint()', 'function render()',
                        'matchCat(p.categoria,cat)', 'inRange(price(p),range)',
                        '$("sort").value'):
            self.assertIn(element, HTML)


if __name__ == "__main__":
    unittest.main()

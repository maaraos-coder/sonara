import unittest
from copy import deepcopy
from project_transfer import project_copy, project_export_requirement


def make_id(name):
    return "_".join(name.lower().split())[:50]


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.a = {"id": "a", "elemento": "Fachada", "indicador": "D2m,nT",
                  "soluciones": [{"id": "s", "proyecto": "Viejo nombre", "curva": [17, 31]}]}
        self.b = {"id": "b", "elemento": "Impacto", "soluciones": [{"id": "i"}]}
        self.project = {
            "id": "edificio", "nombre": "Edificio", "recintos": [{"id": "room"}],
            "objetivo": {"indicador": "TR"}, "requerimiento_activo": self.b,
            "soluciones": [{"id": "legacy"}], "requerimientos": [self.a, self.b],
        }

    def test_copy_does_not_replace_or_edit_existing_document(self):
        original = deepcopy(self.project)
        existing = {"edificio": self.project, "edificio_copia": {"id": "edificio_copia"}}
        pid, copied = project_copy(self.project, "Edificio copia", existing, make_id)
        self.assertEqual(pid, "edificio_copia_2")
        self.assertEqual(copied["id"], pid)
        self.assertEqual(copied["requerimientos"][0]["soluciones"][0]["proyecto"], "Edificio copia")
        copied["requerimientos"][0]["soluciones"][0]["curva"][0] = 0
        self.assertEqual(existing["edificio"], original)

    def test_export_preserves_selected_solutions_without_modifying_source(self):
        original = deepcopy(self.project)
        result = project_export_requirement(self.project, "a", {}, make_id)
        pid, copied = next(iter(result.items()))
        self.assertEqual(copied["id"], pid)
        self.assertEqual(copied["recintos"], original["recintos"])
        self.assertEqual([req["id"] for req in copied["requerimientos"]], ["a"])
        self.assertEqual(copied["requerimiento_activo"], copied["requerimientos"][0])
        self.assertEqual(copied["objetivo"]["indicador"], "D2m,nT")
        self.assertEqual(copied["requerimientos"][0]["soluciones"][0]["curva"], [17, 31])
        self.assertEqual(copied["soluciones"], [])
        self.assertEqual(self.project, original)

    def test_long_project_names_produce_distinct_export_ids(self):
        self.project["nombre"] = "Edificio " * 8
        a = project_export_requirement(self.project, "a", {}, make_id)
        b = project_export_requirement(self.project, "b", a, make_id)
        self.assertTrue(a.keys().isdisjoint(b))


if __name__ == "__main__":
    unittest.main()

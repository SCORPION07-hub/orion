"""Testes de reports/cycle.py (I-48) — sem arquivo próprio de testes.

Cobre: escrita JSON + texto, versionamento sem sobrescrever,
caminho com extensão, criação de diretórios-pai e formatação de
seções. Tudo em diretório temporário.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from reports.cycle import (
    _base_path,
    _format_section,
    _versioned,
    write_cycle_report,
)


class TestWriteCycleReport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "relatorio"

    def tearDown(self):
        self.tmp.cleanup()

    def test_escreve_json_e_txt(self):
        json_path = write_cycle_report(
            self.base, "Título",
            {"Resumo": "texto", "Números": {"a": 1}})
        self.assertEqual(json_path, str(self.base) + ".json")
        data = json.loads(Path(json_path).read_text())
        self.assertEqual(data["title"], "Título")
        self.assertTrue(data["generated_at"].endswith("Z"))
        self.assertEqual(data["sections"]["Números"], {"a": 1})
        txt = Path(str(self.base) + ".txt").read_text()
        self.assertIn("Título", txt)
        self.assertIn("== Resumo ==", txt)
        self.assertIn("texto", txt)
        self.assertIn('"a": 1', txt)

    def test_segunda_escrita_versiona_sem_sobrescrever(self):
        first = write_cycle_report(self.base, "Um", {"A": "1"})
        second = write_cycle_report(self.base, "Dois", {"A": "2"})
        self.assertEqual(first, str(self.base) + ".json")
        self.assertEqual(second, str(self.base) + "_2.json")
        third = write_cycle_report(self.base, "Três", {"A": "3"})
        self.assertEqual(third, str(self.base) + "_3.json")
        self.assertEqual(
            json.loads(Path(first).read_text())["title"], "Um")
        self.assertEqual(
            json.loads(Path(second).read_text())["title"], "Dois")

    def test_caminho_com_extensao_e_pais_criados(self):
        alvo = Path(self.tmp.name) / "sub" / "dir" / "rel.json"
        json_path = write_cycle_report(alvo, "T", {"A": [1, 2]})
        self.assertEqual(json_path, str(alvo))
        # .json é extensão do caminho base: o texto fica em rel.txt.
        txt_path = Path(self.tmp.name) / "sub" / "dir" / "rel.txt"
        self.assertTrue(txt_path.exists())
        self.assertIn("1", txt_path.read_text())

    def test_base_path(self):
        self.assertEqual(_base_path("/x/rel.json"), Path("/x/rel"))
        self.assertEqual(_base_path("/x/rel.txt"), Path("/x/rel"))
        self.assertEqual(_base_path("/x/rel"), Path("/x/rel"))

    def test_versioned_so_versiona_se_existir(self):
        self.assertEqual(_versioned(self.base), self.base)
        Path(str(self.base) + ".txt").write_text("x")
        self.assertEqual(_versioned(self.base),
                         Path(str(self.base) + "_2"))

    def test_format_section_tipos(self):
        self.assertIn("texto", _format_section("S", "texto"))
        self.assertIn('"a": 1', _format_section("S", {"a": 1}))
        self.assertIn("1", _format_section("S", [1, 2]))
        self.assertIn("42", _format_section("S", 42))


if __name__ == "__main__":
    unittest.main()

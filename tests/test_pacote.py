"""Testes de truncamento de pacote — BORDA (I-19).

A metade de truncamento da BORDA depende de ``montar_pacote.py``
(F4-BASE, já existente): com o pacote cortado em 30%, o resumo
(README, página 0) continua legível, porque a ordem é resistente
a corte — página 0 primeiro. Estes testes usam SÓ arquivos
sintéticos em diretório temporário; nunca o holdout nem o banco.
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.montar_pacote import montar, verificar_truncamento  # noqa: E402
from scripts.verificar_pacote import verificar  # noqa: E402


def _fluxo_ordenado(pacote: Path):
    """Bytes do pacote na ordem resistente a corte (FASE4 §4.9.2):
    README (página 0), manifesto, recibo, depois os itens."""
    ordem = [pacote / "README.md", pacote / "manifest.json",
             pacote / "recibo.md"]
    manifesto = json.loads(
        (pacote / "manifest.json").read_text(encoding="utf-8"))
    for item in manifesto["itens"]:
        ordem.append(pacote / item["caminho"])
    return b"".join(p.read_bytes() for p in ordem if p.is_file())


class TestPacoteTruncado(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(
            lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        # Evidência sintética grande: o README tem de caber nos
        # primeiros 30% dos bytes do pacote.
        evidencia = self.tmp / "evidencia.txt"
        evidencia.write_text(
            "linha de evidência sintética\n" * 4000, encoding="utf-8")
        self.evidencia = evidencia

    def _montar(self):
        saida = self.tmp / "pacote"
        montar(
            [(str(self.evidencia), "sustenta o número central"),
             ("scripts/verificar_ancora.py", "âncora verificável")],
            saida, veredito="SEM EVIDÊNCIA DE VANTAGEM",
            numeros={"n_trades": 379, "expectancia": -0.01})
        return saida

    def test_pacote_truncado_30_porcento_mantem_resumo(self):
        saida = self._montar()
        self.assertTrue(verificar_truncamento(saida))
        completo, problemas = verificar(saida)
        self.assertTrue(completo, problemas)
        fluxo = _fluxo_ordenado(saida)
        total = len(fluxo)
        readme = (saida / "README.md").read_bytes()
        # O README inteiro cabe nos primeiros 30% do fluxo.
        self.assertLessEqual(len(readme), 0.30 * total)
        prefixo = fluxo[:int(0.30 * total)]
        self.assertEqual(prefixo[:len(readme)], readme)
        texto = prefixo.decode("utf-8")
        self.assertIn("SEM EVIDÊNCIA DE VANTAGEM", texto)
        self.assertIn("n_trades: 379", texto)
        self.assertIn("expectancia: -0.01", texto)

    def test_resumo_grande_demais_falha_no_truncamento(self):
        # Controle negativo: evidência minúscula — o README domina
        # o pacote e NÃO cabe nos 30%. A checagem tem de morder.
        evidencia = self.tmp / "mini.txt"
        evidencia.write_text("x", encoding="utf-8")
        saida = self.tmp / "pacote-mini"
        montar([(str(evidencia), "")], saida, veredito="V",
               numeros={})
        self.assertFalse(verificar_truncamento(saida))

    def test_pacote_recusa_holdout(self):
        # P-09 / DH-F4.4: o holdout nunca entra no pacote — nem
        # como item citado. Nenhum arquivo do holdout é lido aqui.
        with self.assertRaises(ValueError) as ctx:
            montar([("storage/history_4y/serie.csv", "")],
                   self.tmp / "pacote-holdout", veredito="V",
                   numeros={})
        self.assertIn("history_4y", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()

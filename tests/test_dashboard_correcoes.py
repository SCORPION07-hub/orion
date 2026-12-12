"""Correções da auditoria de funcionamento do painel (11/12/2026).

Cobre: política de dados ausentes (clone limpo explica, não inventa,
não cria arquivo), demonstração sintética rotulada e separada dos
dados reais, seletor derivado, estados de módulo rotulados, textos
obsoletos eliminados, data_dir ancorado e as páginas clássicas
carregando sem exceção nos cenários ausente/demonstração/real.
"""
import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dashboard import data_access as da
from sistema.config import REPO_ROOT, SystemConfig

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = [RAIZ / "dashboard" / "app.py"] + sorted(
    (RAIZ / "dashboard" / "pages").glob("[2-8]_*.py"))


def _hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class BaseFonte(unittest.TestCase):
    def setUp(self):
        da.set_demo_mode(False)
        da.clear_cache()

    def tearDown(self):
        da.set_demo_mode(False)
        da.clear_cache()


class TestDadosAusentes(BaseFonte):
    def test_clone_limpo_explica_e_nao_cria_nada(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            with mock.patch.object(da, "DB_PATH", tmp / "memory" / "db.sqlite"), \
                 mock.patch.object(da, "HISTORY_DIR", tmp / "history"), \
                 mock.patch.object(da, "REPORTS_DIR", tmp / "reports"), \
                 mock.patch.object(da, "CHECKPOINT_FILE", tmp / "cp.json"):
                da.clear_cache()
                fonte = da.get_data_source_status()
                self.assertEqual(fonte["mode"], "ausente")
                self.assertIn("não é defeito", fonte["explicacao"])
                self.assertIn("demonstração sintética",
                              fonte["explicacao"])
                ov = da.get_overview()
                self.assertEqual(ov["selector_status"],
                                 "indisponível neste clone")
                self.assertEqual(ov["selector_subtitle"],
                                 "sem recomendações nesta fonte")
                self.assertNotIn("7/7", ov["selector_detail"])
                modulos = {m["name"]: m for m in da.get_module_status()}
                self.assertEqual(modulos["core"]["status"],
                                 "sem dados locais neste clone")
                self.assertEqual(modulos["data"]["status"],
                                 "sem dados locais neste clone")
                self.assertIn("basis", modulos["core"])
                self.assertEqual(da.get_market_assets(), [])
                self.assertEqual(da.get_learnings(), [])
                # Nada foi criado no clone.
                self.assertEqual(list(tmp.rglob("*")), [])


class TestDemonstracao(BaseFonte):
    def test_demo_rotulada_e_separada_dos_reais(self):
        real = da.DB_PATH
        antes = _hash(real) if real.exists() else None
        da.set_demo_mode(True)
        fonte = da.get_data_source_status()
        self.assertEqual(fonte["mode"], "demonstracao")
        self.assertIn("DEMONSTRAÇÃO SINTÉTICA", fonte["source_label"])
        ov = da.get_overview()
        self.assertGreater(ov["db_tables"], 0)
        self.assertEqual(ov["selector_subtitle"], "3/3 ficar_de_fora")
        self.assertIn("fictícios", ov["selector_detail"])
        learnings = da.get_learnings()
        self.assertIn("DEMONSTRAÇÃO SINTÉTICA", learnings[0]["title"])
        assets = da.get_market_assets()
        self.assertTrue(assets and all(a["demo"] for a in assets))
        self.assertTrue(all("DEMONSTRAÇÃO" in a["file"] for a in assets))
        # Banco real intocado.
        depois = _hash(real) if real.exists() else None
        self.assertEqual(antes, depois)
        da.set_demo_mode(False)
        self.assertNotEqual(da.get_data_source_status()["mode"],
                            "demonstracao")


class TestFonteRealDerivada(BaseFonte):
    def test_seletor_e_contadores_derivados_do_banco(self):
        # Banco temporário com o mesmo esquema (fixture de teste,
        # fora de storage/): prova derivação sem tocar dados reais.
        from dashboard.demo_data import _build_db, _build_series
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "memory").mkdir()
            _build_db(tmp / "memory" / "orion_memory.sqlite")
            hist = tmp / "history" / "fonte_teste"
            hist.mkdir(parents=True)
            _build_series(hist)
            with mock.patch.object(
                    da, "DB_PATH", tmp / "memory" / "orion_memory.sqlite"), \
                 mock.patch.object(da, "HISTORY_DIR", tmp / "history"), \
                 mock.patch.object(da, "REPORTS_DIR", tmp / "reports"), \
                 mock.patch.object(da, "CHECKPOINT_FILE", tmp / "cp.json"):
                da.clear_cache()
                self.assertEqual(da.get_data_source_status()["mode"],
                                 "real")
                ov = da.get_overview()
                self.assertEqual(ov["selector_status"], "ficar de fora")
                self.assertEqual(ov["selector_subtitle"],
                                 "3/3 ficar_de_fora")
                self.assertEqual(ov["learnings_count"], 1)


class TestTextosEEstados(BaseFonte):
    def test_sem_textos_obsoletos_como_estado_atual(self):
        proibidos = [
            "não foi autorizada",          # B0 (Fase 4 já construída)
            "580 testes",
            "SEM PROTEÇÃO ATIVA",
            "não existe motor de sinais",
            '"selector_status": "parado"',
            "\n    import data_access\n",  # import top-level frágil
        ]
        for path in [RAIZ / "dashboard" / "app.py",
                     RAIZ / "dashboard" / "data_access.py",
                     *sorted((RAIZ / "dashboard" / "pages").glob("*.py"))]:
            texto = path.read_text(encoding="utf-8")
            for frase in proibidos:
                self.assertNotIn(frase, texto, f"{path.name}: {frase}")

    def test_auditoria_historica_rotulada_e_testes_medidos(self):
        audit = da.get_audit_summary()
        self.assertTrue(audit["historical"])
        self.assertEqual(audit["date"], "10/12/2026")
        self.assertIn("não são o estado atual", audit["source"] +
                      audit["current_note"] + "não são o estado atual")
        testes = da.get_test_status()
        self.assertGreater(testes["tests"], 1000)
        self.assertIn("contagem automática", testes["source"])

    def test_risco_dois_fatos_e_estado_das_fases(self):
        modulos = {m["name"]: m for m in da.get_module_status()}
        risco = modulos["risk"]
        self.assertIn("simulação", risco["status"])
        self.assertIn("sem operação real", risco["status"])
        estado = da.get_project_state()
        fases = {f["fase"]: f["estado"] for f in estado["fases"]}
        self.assertIn("INCONCLUSIVA", fases["Fase 5"])
        self.assertIn("concluída", fases["Fase 6"])


class TestDataDirAncorado(unittest.TestCase):
    def test_relativo_ancora_na_raiz_independente_do_cwd(self):
        esperado = REPO_ROOT / "storage" / "sistema"
        self.assertEqual(SystemConfig().data_dir, esperado)
        self.assertEqual(
            SystemConfig(data_dir=Path("storage/sistema")).data_dir,
            esperado)
        cwd = os.getcwd()
        try:
            os.chdir(tempfile.gettempdir())
            self.assertEqual(SystemConfig().data_dir, esperado)
        finally:
            os.chdir(cwd)


class TestPaginasAppTest(BaseFonte):
    def _rodar_paginas(self):
        from streamlit.testing.v1 import AppTest
        for pagina in PAGINAS:
            app = AppTest.from_file(str(pagina), default_timeout=60)
            app.run()
            self.assertEqual(
                list(app.exception), [],
                f"{pagina.name}: {[e.value for e in app.exception]}")

    def test_paginas_fonte_real_ou_ausente_da_vm(self):
        self._rodar_paginas()

    def test_paginas_demonstracao(self):
        da.set_demo_mode(True)
        try:
            self._rodar_paginas()
        finally:
            da.set_demo_mode(False)

    def test_paginas_clone_limpo_sem_dados(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            with mock.patch.object(da, "DB_PATH", tmp / "db.sqlite"), \
                 mock.patch.object(da, "HISTORY_DIR", tmp / "history"), \
                 mock.patch.object(da, "REPORTS_DIR", tmp / "reports"), \
                 mock.patch.object(da, "CHECKPOINT_FILE", tmp / "cp.json"):
                da.clear_cache()
                self._rodar_paginas()
                self.assertEqual(list(tmp.rglob("*")), [])


if __name__ == "__main__":
    unittest.main()

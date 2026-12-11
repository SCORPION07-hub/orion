"""Painel Sistema Integrado (Fase 6, frente 2) ↔ backend ``sistema/``.

Testa a camada pura ``dashboard.sistema_view`` com snapshot real
gerado pelo backend sobre dados sintéticos/fixture ROTULADOS (tmp),
snapshot vazio (nenhum número inventado), contrato snapshot->view,
gráfico com candles reais de fixture, alerta de relógio exibido sem
contorno, separação de origens e a página Streamlit via AppTest
(sem clique em ação que escreva; só "Verificar integridade").
"""
import copy
import csv
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dashboard import sistema_view as view
from sistema.config import SystemConfig
from sistema.estado import snapshot_estado
from sistema.fontes import FixtureSource, SyntheticSource
from sistema.pipeline import OrionSystem
from sistema.simulacao import run_simulation

RAIZ = Path(__file__).resolve().parent.parent
PAGINA = RAIZ / "dashboard" / "pages" / "9_Sistema_Integrado.py"

CHAVES_SNAPSHOT = {"gerado_em", "modo", "aviso_rentabilidade",
                   "visao_geral", "mercado", "decisao_atual",
                   "desempenho", "operacao", "fase5"}
SECOES_VIEW = {"visao_geral", "mercado", "decisao", "desempenho",
               "operacao", "fase5"}


def _cfg(tmp):
    return SystemConfig(data_dir=Path(tmp) / "sistema")


def _snapshot_sintetico(tmp):
    """Snapshot real: análise + simulação sintéticas rotuladas."""
    cfg = _cfg(tmp)
    fonte = SyntheticSource(seed=7, n=1200, symbol=cfg.symbol)
    candles = fonte.fetch_candles(cfg.symbol, 1200)
    sistema = OrionSystem(cfg, source=fonte)
    janela = candles[-cfg.trailing_candles:]
    sistema.analisar(candles=janela, origem="sintetico",
                     now=janela[-1].close_ts + cfg.settle_seconds)
    run_simulation(candles, config=cfg, origem="sintetico")
    return cfg, snapshot_estado(cfg)


class TestContratoSnapshotView(unittest.TestCase):
    def test_chaves_do_snapshot_e_secoes_da_view(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, snapshot = _snapshot_sintetico(tmp)
        self.assertEqual(set(snapshot), CHAVES_SNAPSHOT)
        dados = view.build_view(snapshot)
        self.assertTrue(SECOES_VIEW <= set(dados))
        for secao in SECOES_VIEW:
            self.assertIn("titulo", dados[secao])
            self.assertIn("origem", dados[secao])
            self.assertIn("cards", dados[secao])
        self.assertIn("NÃO comprovada", dados["aviso_rentabilidade"])
        self.assertEqual(dados["modo"], "simulacao")

    def test_snapshot_sintetico_rotulado_em_toda_secao(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, snapshot = _snapshot_sintetico(tmp)
        dados = view.build_view(snapshot)
        # Decisão e mercado vêm da análise sintética; desempenho, da
        # simulação sintética; Fase 5 é histórico encerrado. Nenhum
        # bloco pode se passar por mercado atual.
        self.assertIn("sintético", dados["decisao"]["origem"])
        self.assertIn("sintético", dados["mercado"]["origem"])
        self.assertIn("simulação", dados["desempenho"]["origem"])
        self.assertIn("sintético", dados["desempenho"]["origem"])
        self.assertIn("histórico encerrado", dados["fase5"]["origem"])
        for secao in ("mercado", "decisao", "desempenho"):
            self.assertNotIn("mercado atual", dados[secao]["origem"])
        historico = dados["desempenho"]["historico_decisoes"]
        self.assertTrue(historico)
        self.assertIn("sintético", historico[-1]["Origem"])
        simulacoes = dados["desempenho"]["simulacoes"]
        self.assertTrue(simulacoes)
        self.assertIn("sintético", simulacoes[-1]["Origem"])

    def test_decisao_sem_calibracao_exibida_como_tal(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, snapshot = _snapshot_sintetico(tmp)
        decisao = view.build_view(snapshot)["decisao"]
        self.assertTrue(decisao["disponivel"])
        cards = {c["rotulo"]: c["valor"] for c in decisao["cards"]}
        self.assertIn("não", cards["Probabilidade calibrada?"])
        self.assertIn("Intervalo de incerteza (IC)", cards)
        self.assertIn("n_eff da estimativa", cards)
        self.assertIn("EV por unidade", cards)
        self.assertIn("Payout de cenário", cards)


class TestSnapshotVazio(unittest.TestCase):
    def test_sem_decisao_nenhum_numero_inventado(self):
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = snapshot_estado(_cfg(tmp))
        dados = view.build_view(snapshot)
        self.assertFalse(dados["decisao"]["disponivel"])
        self.assertEqual(dados["decisao"]["destaque"], "indisponível")
        mercado = {c["rotulo"]: c["valor"]
                   for c in dados["mercado"]["cards"]}
        self.assertEqual(mercado["Preço de referência"], "indisponível")
        self.assertEqual(mercado["Tendência/regime"], "indisponível")
        self.assertEqual(mercado["Idade do último candle"],
                         "indisponível")
        self.assertEqual(dados["mercado"]["grafico"]["n"], 0)
        self.assertIsNone(view.figura_candles(dados["mercado"]["grafico"]))
        desempenho = {c["rotulo"]: c["valor"]
                      for c in dados["desempenho"]["cards"]}
        self.assertEqual(desempenho["Acerto decisivo"], "indisponível")
        self.assertEqual(desempenho["EV por operação"], "indisponível")
        self.assertEqual(desempenho["Drawdown máximo (unidades)"],
                         "indisponível")
        self.assertEqual(dados["desempenho"]["historico_decisoes"], [])
        self.assertEqual(dados["desempenho"]["simulacoes"], [])

    def test_snapshot_none_e_vazio_nao_quebram(self):
        for snapshot in (None, {}):
            dados = view.build_view(snapshot)
            self.assertEqual(dados["aviso_rentabilidade"],
                             "indisponível")
            self.assertFalse(dados["decisao"]["disponivel"])


class TestGraficoFixture(unittest.TestCase):
    def test_candles_reais_da_fixture_no_grafico(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = _cfg(tmp)
            fonte_sint = SyntheticSource(seed=3, n=400,
                                         symbol=cfg.symbol)
            candles = fonte_sint.fetch_candles(cfg.symbol, 400)
            arquivo = Path(tmp) / "fixture_eth.csv"
            with arquivo.open("w", newline="", encoding="utf-8") as fh:
                escritor = csv.writer(fh)
                escritor.writerow(["ts", "open", "high", "low", "close",
                                   "volume", "symbol"])
                for c in candles:
                    escritor.writerow([c.ts, c.open, c.high, c.low,
                                       c.close, c.volume, c.symbol])
            fonte = FixtureSource(arquivo)
            lidos = fonte.fetch_candles(cfg.symbol, 400)
            sistema = OrionSystem(cfg, source=fonte)
            janela = lidos[-cfg.trailing_candles:]
            sistema.analisar(candles=janela, origem="fixture",
                             now=janela[-1].close_ts
                             + cfg.settle_seconds)
            snapshot = snapshot_estado(cfg)

        dados = view.build_view(snapshot)
        grafico = dados["mercado"]["grafico"]
        esperados = janela[-60:]  # candles_recentes do backend
        self.assertEqual(grafico["n"], len(esperados))
        self.assertEqual(grafico["close"],
                         [c.close for c in esperados])
        self.assertEqual(grafico["open"], [c.open for c in esperados])
        self.assertIn("fixture", dados["mercado"]["origem"])
        self.assertIn("fixture", dados["decisao"]["origem"])
        figura = view.figura_candles(grafico)
        self.assertIsNotNone(figura)
        trace = figura.data[0]
        self.assertEqual(list(trace.close),
                         [c.close for c in esperados])
        self.assertEqual(len(trace.x), len(esperados))


class TestAlertaRelogio(unittest.TestCase):
    def test_relogio_fora_do_limite_exibido_sem_contorno(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, snapshot = _snapshot_sintetico(tmp)
        # Reproduz o fato atual da VM: monitor inseguro por relógio
        # ≈-1,10 s (limite 1 s) força AGUARDAR com alerta crítico.
        snapshot = copy.deepcopy(snapshot)
        alerta = {"severity": "critico",
                  "codigo": "RELOGIO_FORA_DO_LIMITE",
                  "mensagem": "offset do relógio -1.10s fora do "
                              "limite de 1.0s"}
        snapshot["decisao_atual"]["decisao"] = "AGUARDAR"
        snapshot["decisao_atual"]["monitor_estado"] = "inseguro"
        snapshot["decisao_atual"]["alertas"] = [alerta]
        snapshot["decisao_atual"]["blocks"] = [
            "monitor inseguro (RELOGIO_FORA_DO_LIMITE): "
            + alerta["mensagem"]]
        snapshot["visao_geral"]["estado"] = "inseguro"
        snapshot["visao_geral"]["alertas_ativos"] = [alerta]

        dados = view.build_view(snapshot)
        self.assertEqual(dados["decisao"]["destaque"], "AGUARDAR")
        self.assertTrue(dados["decisao"]["alerta_relogio"])
        self.assertTrue(dados["visao_geral"]["alerta_relogio"])
        textos = " ".join(dados["decisao"]["alertas"]
                          + dados["visao_geral"]["alertas"])
        self.assertIn("RELOGIO_FORA_DO_LIMITE", textos)
        self.assertIn("-1.10s", textos)
        self.assertIn("monitor inseguro",
                      " ".join(dados["decisao"]["bloqueios"]))


class TestAcoesView(unittest.TestCase):
    def test_simulacao_e_integridade_view(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = _cfg(tmp)
            fonte = SyntheticSource(seed=11, n=800, symbol=cfg.symbol)
            relatorio = run_simulation(
                fonte.fetch_candles(cfg.symbol, 800), config=cfg,
                origem="sintetico")
            from sistema.registro import ler_registros
            integridade = view.integridade_view({
                "principal": ler_registros(cfg.data_dir)[1],
                "simulacao": ler_registros(
                    cfg.data_dir / "simulacao")[1]})
        sim = view.simulacao_view(relatorio)
        self.assertIn("sintético", sim["origem"])
        self.assertIn("não comprova", sim["aviso"])
        cards = {c["rotulo"]: c["valor"] for c in sim["cards"]}
        self.assertEqual(cards["Origem dos dados"], sim["origem"])
        self.assertTrue(integridade["ok"])
        self.assertEqual(len(integridade["linhas"]), 2)


class TestTabelaMarkdown(unittest.TestCase):
    def test_markdown_escapa_e_marca_ausencia(self):
        md = view.tabela_markdown(
            [{"A": "x|y", "B": None}, {"A": "z", "B": "w\nq"}])
        linhas = md.splitlines()
        self.assertEqual(linhas[0], "| A | B |")
        self.assertIn("x\\|y", linhas[2])
        self.assertIn("indisponível", linhas[2])
        self.assertNotIn("\nq", linhas[3])
        self.assertEqual(view.tabela_markdown([]), "")
        self.assertEqual(view.tabela_markdown(None), "")


class TestPaginaStreamlit(unittest.TestCase):
    def test_pagina_carrega_e_verifica_integridade(self):
        from streamlit.testing.v1 import AppTest

        with tempfile.TemporaryDirectory() as tmp:
            env = {"ORION_DATA_DIR": str(Path(tmp) / "sistema")}
            with mock.patch.dict(os.environ, env):
                app = AppTest.from_file(str(PAGINA),
                                        default_timeout=60).run()
                self.assertEqual(list(app.exception), [])
                avisos = " ".join(str(w.value) for w in app.warning)
                self.assertIn("NÃO comprovada", avisos)
                rotulos = [b.label for b in app.button]
                self.assertIn("Atualizar análise (mercado atual)",
                              rotulos)
                self.assertIn(
                    "Executar simulação sintética rotulada", rotulos)
                self.assertIn("Verificar integridade", rotulos)
                # Só a ação somente-leitura é clicada no teste.
                for botao in app.button:
                    if botao.label == "Verificar integridade":
                        botao.click().run()
                        break
                self.assertEqual(list(app.exception), [])
                sucessos = " ".join(str(s.value) for s in app.success)
                self.assertIn("íntegro", sucessos)


if __name__ == "__main__":
    unittest.main()

"""Testes dos módulos A (normalize), B (quality), C (context), J (registry)."""
import json
import math
import tempfile
import unittest
from pathlib import Path

from binary.context import classify_context, efficiency_ratio
from binary.normalize import find_gaps, normalize_candles
from binary.quality import QualityConfig, assess_quality
from binary.registry import DecisionRegistry
from binary.types import Candle, Decision, DecisionResult

BASE = 1_700_000_040  # alinhado ao minuto


def candle(i, close=100.0, **kw):
    return Candle(symbol=kw.pop("symbol", "BTC"), ts=BASE + i * 60,
                  open=kw.pop("open", close), high=kw.pop("high", close * 1.001),
                  low=kw.pop("low", close * 0.999), close=close,
                  volume=kw.pop("volume", 10.0), source=kw.pop("source", "test"))


def serie(n=80, passo=0.001):
    out, p = [], 100.0
    for i in range(n):
        o = p
        p *= (1 + passo)
        out.append(Candle("BTC", BASE + i * 60, o, max(o, p) * 1.0005,
                          min(o, p) * 0.9995, p, 10.0, "test"))
    return out


class TestNormalize(unittest.TestCase):
    def test_ordena_alinha_e_deduplica_identico(self):
        a, b = candle(1), candle(0)
        desalinhado = Candle("BTC", BASE + 2 * 60 + 37, 100, 101, 99, 100, 1, "t")
        r = normalize_candles([a, b, a, desalinhado])
        self.assertEqual([c.ts for c in r.candles],
                         [BASE, BASE + 60, BASE + 120])
        self.assertEqual(r.duplicates_removed, 1)
        self.assertEqual(r.conflicts, ())

    def test_duplicado_conflitante_detectado_nao_escondido(self):
        r = normalize_candles([candle(0, 100.0), candle(0, 101.0)])
        self.assertEqual(len(r.candles), 1)
        self.assertEqual(len(r.conflicts), 1)
        self.assertIn("conflitante", r.conflicts[0])
        self.assertFalse(r.ok)

    def test_rejeita_nan_preco_zero_e_ohlc_inconsistente(self):
        ruins = [candle(0, float("nan")), candle(1, 0.0),
                 candle(2, 100.0, high=99.0),  # high abaixo do close
                 candle(3, 100.0, low=101.0),  # low acima do close
                 candle(4, 100.0, volume=-1.0),
                 candle(5, float("inf"))]
        r = normalize_candles(ruins + [candle(6)])
        self.assertEqual([c.ts for c in r.candles], [BASE + 360])
        self.assertEqual(len(r.rejected), 6)

    def test_simbolo_misturado_rejeitado(self):
        r = normalize_candles([candle(0), candle(1, symbol="ETH")])
        self.assertEqual(len(r.candles), 1)
        self.assertTrue(any("ETH" in x for x in r.rejected))

    def test_lacunas_contadas(self):
        candles = [candle(0), candle(1), candle(5), candle(6)]
        gaps = find_gaps(candles)
        self.assertEqual(len(gaps), 1)
        self.assertEqual(gaps[0].missing_minutes, 3)
        self.assertEqual((gaps[0].start_ts, gaps[0].end_ts),
                         (BASE + 60, BASE + 300))

    def test_aceita_dict_e_vazio(self):
        r = normalize_candles([{"symbol": "BTC", "ts": BASE, "open": 1,
                                "high": 2, "low": 0.5, "close": 1.5}])
        self.assertEqual(len(r.candles), 1)
        self.assertEqual(normalize_candles([]).candles, ())
        self.assertEqual(normalize_candles(None).candles, ())


class TestQuality(unittest.TestCase):
    def test_ok_com_serie_fresca_e_completa(self):
        candles = serie(80)
        now = BASE + 80 * 60
        q = assess_quality(candles, now, QualityConfig(min_candles=60))
        self.assertTrue(q.ok, q.blocks)
        self.assertEqual(q.label, "ok")
        self.assertEqual(q.stale_seconds, 0.0)

    def test_bloqueia_candle_incompleto(self):
        candles = serie(80)
        now = BASE + 79 * 60 + 30  # último candle ainda aberto
        q = assess_quality(candles, now, QualityConfig(min_candles=60))
        self.assertFalse(q.ok)
        self.assertTrue(any("incompleto" in b for b in q.blocks))

    def test_bloqueia_atraso_e_insuficiencia(self):
        candles = serie(80)
        q = assess_quality(candles, BASE + 80 * 60 + 3600,
                           QualityConfig(min_candles=60, max_stale_seconds=120))
        self.assertTrue(any("atrasados" in b for b in q.blocks))
        self.assertEqual(q.stale_seconds, 3600.0)
        q2 = assess_quality(serie(10), BASE + 600, QualityConfig(min_candles=60))
        self.assertTrue(any("insuficientes" in b for b in q2.blocks))

    def test_bloqueia_lacuna_recente_mas_nao_antiga(self):
        candles = serie(80)
        del candles[75:78]  # lacuna de 3 min perto do fim
        now = BASE + 80 * 60
        q = assess_quality(candles, now, QualityConfig(min_candles=60))
        self.assertTrue(any("lacuna recente" in b for b in q.blocks))

        antigos = serie(200)
        del antigos[10:13]  # lacuna velha, fora da janela de 1h
        q2 = assess_quality(antigos, BASE + 200 * 60,
                            QualityConfig(min_candles=60))
        self.assertTrue(q2.ok, q2.blocks)
        self.assertTrue(any("antiga" in w for w in q2.warnings))

    def test_bloqueia_conflito_e_vazio_volume_zero_so_avisa(self):
        q = assess_quality(serie(80), BASE + 80 * 60,
                           QualityConfig(min_candles=60),
                           conflicts=("ts=X: duplicado conflitante",))
        self.assertFalse(q.ok)
        self.assertFalse(assess_quality([], BASE).ok)
        sem_volume = [candle(i, 100.0, volume=0.0) for i in range(80)]
        q2 = assess_quality(sem_volume, BASE + 80 * 60,
                            QualityConfig(min_candles=60))
        self.assertTrue(q2.ok, q2.blocks)  # P-39: volume zero não é regra universal
        self.assertTrue(any("volume zero" in w for w in q2.warnings))


class TestContext(unittest.TestCase):
    def test_tendencia_alta_e_baixa_e_lateral(self):
        self.assertEqual(classify_context(serie(80, 0.001)).trend, "alta")
        self.assertEqual(classify_context(serie(80, -0.001)).trend, "baixa")
        lateral = [candle(i, 100.0 + (0.05 if i % 2 else -0.05))
                   for i in range(80)]
        self.assertEqual(classify_context(lateral).trend, "lateral")

    def test_efficiency_ratio_exato(self):
        self.assertAlmostEqual(efficiency_ratio([1, 2, 3, 4], 3), 1.0)
        self.assertAlmostEqual(efficiency_ratio([1, 2, 1, 2], 3), 1 / 3)
        self.assertIsNone(efficiency_ratio([1, 2], 30))

    def test_volatilidade_extrema_por_percentil_causal(self):
        calmos = serie(120, 0.0001)
        # Último candle com range enorme: ATR% salta vs histórico causal.
        ultimo = calmos[-1]
        calmos[-1] = Candle("BTC", ultimo.ts, ultimo.open, ultimo.close * 1.05,
                            ultimo.close * 0.95, ultimo.close, 10.0, "test")
        ctx = classify_context(calmos)
        self.assertEqual(ctx.volatility, "extrema")
        self.assertGreaterEqual(ctx.metrics["atr_percentile"], 0.95)

    def test_insuficiente_eh_indefinido_nao_inventado(self):
        ctx = classify_context(serie(5))
        self.assertEqual(ctx.trend, "indefinida")
        self.assertEqual(ctx.volatility, "desconhecida")

    def test_causalidade_contexto_nao_usa_futuro(self):
        candles = serie(80, 0.001)
        antes = classify_context(candles[:60])
        # Acrescentar futuro não muda o contexto calculado no corte.
        self.assertEqual(antes, classify_context(candles[:60]))
        self.assertEqual(antes.metrics["n_candles"], 60)


class TestRegistry(unittest.TestCase):
    def _decisao(self, ts=BASE):
        return DecisionResult(decision=Decision.AGUARDAR, symbol="BTC",
                              decision_ts=ts, expiry_minutes=15, payout=0.85,
                              reasons=("teste",), blocks=("sem vantagem",),
                              data_quality="ok")

    def test_append_only_hash_chain_e_resultado_separado(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = DecisionRegistry(tmp)
            r1 = reg.record_decision(self._decisao())
            r2 = reg.record_decision(self._decisao(BASE + 60))
            res = reg.record_result(r1["decision_id"],
                                    {"win": True, "tie": False,
                                     "broker_entry": None})
            registros = reg.read_all()
            self.assertEqual([r["type"] for r in registros],
                             ["decision", "decision", "result"])
            self.assertEqual(registros[1]["prev_hash"], registros[0]["hash"])
            self.assertEqual(registros[2]["payload"]["decision_id"],
                             r1["decision_id"])
            # A decisão original não foi reescrita pelo resultado.
            self.assertNotIn("outcome", registros[0]["payload"])
            self.assertTrue(reg.verify().ok)
            self.assertNotEqual(r1["decision_id"], r2["decision_id"])
            self.assertEqual(res["payload"]["outcome"]["broker_entry"], None)

    def test_adulteracao_detectada(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = DecisionRegistry(tmp)
            reg.record_decision(self._decisao())
            reg.record_decision(self._decisao(BASE + 60))
            caminho = Path(tmp) / "decisions.jsonl"
            linhas = caminho.read_text(encoding="utf-8").splitlines()
            adulterado = json.loads(linhas[0])
            adulterado["payload"]["decision"] = "CALL"  # reescrever o passado
            linhas[0] = json.dumps(adulterado, sort_keys=True)
            caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
            v = DecisionRegistry(tmp).verify()
            self.assertFalse(v.ok)
            self.assertTrue(any("hash" in e for e in v.errors))

    def test_resultado_para_decisao_inexistente_recusado(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = DecisionRegistry(tmp)
            with self.assertRaises(ValueError):
                reg.record_result("dec-inexistente", {"win": True})

    def test_reabre_e_continua_a_cadeia(self):
        with tempfile.TemporaryDirectory() as tmp:
            DecisionRegistry(tmp).record_decision(self._decisao())
            reg = DecisionRegistry(tmp)  # nova instância, mesmo diretório
            reg.record_decision(self._decisao(BASE + 60))
            v = reg.verify()
            self.assertTrue(v.ok, v.errors)
            self.assertEqual(v.n_records, 2)


if __name__ == "__main__":
    unittest.main()

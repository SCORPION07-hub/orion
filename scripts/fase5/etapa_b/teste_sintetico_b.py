"""Teste sintético da preparação da Etapa B — sem rede, sem forward.

Exercita, em diretório temporário: hash de congelamento, registry
append-only com hash-chain (decisão antes do desfecho, AGUARDAR,
lacuna, reconciliação sem edição, retomada idempotente sem duplicar),
detecção de adulteração, âncora, relatório mensal sem eficácia e a
matemática dos marcos/paradas (eficácia, futilidade, poder condicional).
"""
from __future__ import annotations

import json
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import etapa_b as B  # noqa: E402

T0 = 1_800_000_000 - (1_800_000_000 % 300)  # grade alinhada


def candles_sinteticos(inicio: int, n: int, preco0: float = 2000.0):
    saida = []
    for i in range(n):
        # Queda suave com oscilação: gera extremos de banda+RSI às vezes.
        preco = preco0 - i * 0.7 + 6 * math.sin(i / 9)
        saida.append({"ts": inicio + i * 60, "open": preco,
                      "high": preco + 1.5, "low": preco - 1.5,
                      "close": preco - 0.4, "volume": 10.0})
    return saida


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        dir_b = Path(tmp) / "etapa_b"
        svc = B.ServicoEtapaB(dir_b=dir_b, settle_s=0)
        integ = svc.verificar_integridade()
        assert integ["hash_congelamento"]["confere"], integ
        assert integ["ok"], integ
        print("hash de congelamento: OK")

        agora = T0 + 60
        svc.iniciar(agora)
        # Trailing completo terminando na grade T0 + trecho de expiração.
        svc.registrar_candles(
            candles_sinteticos(T0 - 299 * 60, 300 + 16), T0 + 2000)
        reg = svc.decidir_grade(T0, agora)
        assert reg and reg["type"] == "decisao", reg
        assert reg["payload"]["antes_do_desfecho"] is True
        # Idempotência: mesma grade não duplica.
        assert svc.decidir_grade(T0, agora) is None
        print("decisão antes do desfecho + idempotência: OK",
              "sinal_primario=", bool(reg["payload"]["sinal_primario"]))

        # AGUARDAR por qualidade: grade sem trailing completo.
        reg2 = svc.decidir_grade(T0 + 300, agora + 300)
        # trailing existe (candles até T0+960); força lacuna removendo
        # um candle do cache em memória de uma segunda instância.
        svc2 = B.ServicoEtapaB(dir_b=dir_b, settle_s=0)
        del svc2.candles[T0 + 300]
        reg3 = svc2.decidir_grade(T0 + 600, agora + 600)
        assert reg3["payload"]["qualidade"] == "aguardar_qualidade", reg3
        assert reg3["payload"]["sinal_primario"] is None
        print("AGUARDAR por qualidade registrado: OK")

        # Decisão tardia vira lacuna, nunca decisão retroativa.
        reg4 = svc.decidir_grade(T0 + 900, T0 + 900 + 2000)
        assert reg4["type"] == "lacuna", reg4
        print("decisão tardia -> lacuna: OK")

        # Reconciliação posterior sem editar a decisão.
        antes = svc.registry.path.read_bytes()
        n = svc.reconciliar(T0 + 2000)
        assert n >= 1
        depois = svc.registry.path.read_bytes()
        assert depois.startswith(antes), "registry editou prefixo!"
        assert svc.reconciliar(T0 + 3000) == 0  # sem duplicar desfecho
        print("reconciliação append-only sem duplicar: OK")

        # Retomada: nova instância enxerga o estado e não duplica.
        svc3 = B.ServicoEtapaB(dir_b=dir_b, settle_s=0)
        assert svc3.decidir_grade(T0, agora) is None
        verif = svc3.registry.verify()
        assert verif["ok"], verif
        print("retomada + verify da cadeia: OK", verif["n_records"],
              "registros")

        # Âncora semanal (sintética) e relatório mensal sem eficácia.
        ancora = svc3.ancora(T0 + 4000)
        assert ancora["hash_final"] == verif["hash_final"]
        import datetime
        dt = datetime.datetime.fromtimestamp(T0, datetime.timezone.utc)
        rel = svc3.relatorio_mensal(dt.year, dt.month)
        assert "z" not in rel and "ev" not in rel, rel
        print("âncora + relatório mensal sem eficácia: OK")

        # Adulteração interna é detectada.
        linhas = svc3.registry.path.read_text(encoding="utf-8").splitlines()
        adulterado = json.loads(linhas[1])
        adulterado["payload"]["registrado_em"] = "1970-01-01T00:00:00Z"
        linhas[1] = json.dumps(adulterado, sort_keys=True)
        svc3.registry.path.write_text("\n".join(linhas) + "\n",
                                      encoding="utf-8")
        assert not svc3.registry.verify()["ok"]
        print("adulteração detectada pela cadeia: OK")

    # Falha de coleta (timeout/429) não derruba o serviço: retorna
    # parcial, registra qualidade e a grade vira AGUARDAR/lacuna.
    with tempfile.TemporaryDirectory() as tmp:
        import requests as _req
        svc_f = B.ServicoEtapaB(dir_b=Path(tmp) / "etapa_b", settle_s=0)
        svc_f.iniciar(T0)
        original = _req.Session.get
        try:
            def _timeout(self, *a, **k):
                raise _req.ReadTimeout("timeout sintético")
            _req.Session.get = _timeout
            obtidos = svc_f.buscar_candles_coinbase(T0, T0 + 3600)
        finally:
            _req.Session.get = original
        assert obtidos == []
        eventos = [r for r in svc_f.registry.read_all()
                   if r["type"] == "qualidade"
                   and r["payload"].get("evento")
                   == "falha_coleta_coinbase"]
        assert len(eventos) == 1, eventos
        print("falha de coleta sem derrubar serviço: OK")


    # ---- Endurecimento 11/12/2026 (símbolo, settle, correção,
    # dedupe de conflito, âncora idempotente, motor preguiçoso,
    # restauração do estado de risco).
    with tempfile.TemporaryDirectory() as tmp:
        from binary.probability import ProbabilityEstimator as _PE
        rapido = lambda: _PE()  # noqa: E731
        dir_h = Path(tmp) / "etapa_b"
        svc_h = B.ServicoEtapaB(dir_b=dir_h, treinar=rapido)
        assert svc_h._motor is None, "motor não pode treinar na construção"
        svc_h.iniciar(T0 + 60)
        # Settle padrão (180 s): candle recém-fechado não entra.
        r = svc_h.registrar_candles(candles_sinteticos(T0, 1), T0 + 61)
        assert r["aceitos"] == 0 and r["nao_assentados"] == 1, r
        r = svc_h.registrar_candles(candles_sinteticos(T0, 1), T0 + 241)
        assert r["aceitos"] == 1, r
        print("assentamento de candle (settle): OK")

        # Candle jovem placeholder corrigido por linha que supersede,
        # original preservada, evento com antes/depois.
        svc_h.candles[T0 + 60] = {"ts": T0 + 60, "open": 1.0, "high": 1.0,
                                  "low": 1.0, "close": 1.0, "volume": 0.0,
                                  "coletado_em": B.iso(T0 + 70)}
        with svc_h.arq_candles.open("a", encoding="utf-8") as fh:
            fh.write(B._canon(svc_h.candles[T0 + 60]) + "\n")
        corrigidos = svc_h.corrigir_candles(
            candles_sinteticos(T0 + 60, 1), T0 + 400)
        assert len(corrigidos) == 1 and svc_h.candles[T0 + 60]["volume"] > 0
        linhas = svc_h.arq_candles.read_text(encoding="utf-8").splitlines()
        assert any('"volume":0.0' in l for l in linhas), "original sumiu"
        print("correção append-only de candle jovem: OK")

        # Conflito repetido do mesmo ts gera um único evento.
        svc_h.registrar_candles(candles_sinteticos(T0, 1, preco0=9999.0),
                                T0 + 500)
        svc_h.registrar_candles(candles_sinteticos(T0, 1, preco0=8888.0),
                                T0 + 560)
        eventos = [x for x in svc_h.registry.read_all()
                   if x["payload"].get("evento")
                   == "candle_conflitante_ignorado"]
        assert len(eventos) == 1, eventos
        print("dedupe de evento de conflito: OK")

        # Âncora idempotente: segunda chamada no mesmo dia não falha
        # nem duplica registro.
        a1 = svc_h.ancora(T0 + 4000)
        n1 = len(svc_h.registry.read_all())
        a2 = svc_h.ancora(T0 + 4100)
        assert a1 == a2 and len(svc_h.registry.read_all()) == n1
        print("âncora idempotente: OK")

    with tempfile.TemporaryDirectory() as tmp:
        from binary.probability import ProbabilityEstimator as _PE
        dir_s = Path(tmp) / "etapa_b"
        svc_s = B.ServicoEtapaB(dir_b=dir_s, settle_s=0,
                                treinar=lambda: _PE())
        svc_s.iniciar(T0 + 60)
        svc_s.registrar_candles(candles_sinteticos(T0 - 299 * 60, 316),
                                T0 + 2000)
        reg = svc_s.decidir_grade(T0, T0 + 60)
        blocos = " ".join(reg["payload"]["decisao_motor"]["blocks"])
        assert "ETH' !=" not in blocos and "sem candles" not in blocos, blocos
        print("decisão secundária sem rejeição de símbolo: OK",
              reg["payload"]["decisao_motor"]["decision"])
        # Estado de risco restaurado dos desfechos após reinício.
        svc_s.registry.append("desfecho", {
            "decision_id": reg["record_id"], "t_grade": T0,
            "resultado_primario": "loss", "registrado_em": B.iso(T0 + 2000)})
        svc_s2 = B.ServicoEtapaB(dir_b=dir_s, settle_s=0,
                                 treinar=lambda: _PE())
        assert svc_s2.motor.risk_state.consecutive_losses == 1
        print("estado de risco restaurado na retomada: OK")

    # Matemática dos marcos/paradas (valores da V2 §7.2/§7.4).
    assert abs(B.poder_condicional(0.58, 0.5) - 0.10) < 0.01
    assert abs(B.poder_condicional(0.94, 0.75) - 0.10) < 0.01
    stats = {"n_bruto_decisivo": 700, "wins": 430, "p_cond": 430 / 700,
             "n_eff": 650.0, "z": 3.80, "ev_ref_aprox": 0.106}
    assert B.avaliar_marco(stats, 0)["desfecho"] == \
        "parada_eficacia_referencia"
    stats2 = dict(stats, z=0.30, n_eff=1300.0)
    assert B.avaliar_marco(stats2, 1)["desfecho"] == "parada_futilidade"
    stats3 = dict(stats, z=1.00, n_eff=2600.0)
    assert B.avaliar_marco(stats3, 3)["desfecho"] == "fecha_sem_eficacia"
    print("marcos O'Brien-Fleming/futilidade: OK")
    print("TODOS OS TESTES SINTÉTICOS DA ETAPA B PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

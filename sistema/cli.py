"""CLI do sistema ORION (Fase 6): ``python -m sistema <comando>``.

Comandos: status | analisar | simular | verificar | backup |
restaurar | monitorar. Saída JSON legível em stdout; erro em JSON no
stderr. Códigos de saída: 0 sucesso (AGUARDAR é sucesso — é o sistema
funcionando), 1 erro de execução/verificação reprovada, 2 uso
inválido (argparse) ou monitor inseguro.

Somente simulação: nenhum comando executa ordem, fala com corretora
ou usa dinheiro real. ``analisar --fonte coinbase`` lê a API pública
da Coinbase (sem chave); fixture/sintético são rotulados como tal.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path

from .config import SystemConfig
from .estado import snapshot_estado
from .fontes import CoinbaseM1Source, FixtureSource, SourceError, \
    SyntheticSource
from .monitor import HealthMonitor, sondar_relogio_coinbase
from .pipeline import OrionSystem
from .registro import RegistryError, SystemRegistry
from .simulacao import run_simulation


def _config(args) -> SystemConfig:
    cfg = SystemConfig.from_env()
    mudancas = {}
    if getattr(args, "data_dir", None):
        mudancas["data_dir"] = Path(args.data_dir)
    if getattr(args, "symbol", None):
        mudancas["symbol"] = args.symbol
    return dataclasses.replace(cfg, **mudancas) if mudancas else cfg


def _fonte(args, cfg):
    """Devolve (fonte, origem) conforme --fonte."""
    if args.fonte == "fixture":
        if not args.caminho:
            raise ValueError("--fonte fixture exige CAMINHO do arquivo")
        return FixtureSource(args.caminho), "fixture"
    if args.fonte == "sintetico":
        return SyntheticSource(seed=args.seed, n=args.n,
                               symbol=cfg.symbol), "sintetico"
    return CoinbaseM1Source(settle_seconds=cfg.settle_seconds), \
        "mercado_atual"


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


def cmd_status(args) -> int:
    _imprimir(snapshot_estado(_config(args)))
    return 0


def cmd_analisar(args) -> int:
    cfg = _config(args)
    fonte, origem = _fonte(args, cfg)
    sistema = OrionSystem(cfg, source=fonte)
    if origem == "mercado_atual":
        resultado = sistema.analisar(payout=args.payout, origem=origem)
    else:
        # Fixture/sintético: instante da análise = fechamento do
        # último candle + assentamento (rotulado, sem fingir "agora").
        candles = fonte.fetch_candles(cfg.symbol, cfg.trailing_candles)
        agora = candles[-1].close_ts + cfg.settle_seconds
        resultado = sistema.analisar(candles=candles, payout=args.payout,
                                     now=agora, origem=origem)
    _imprimir(resultado)
    return 0


def cmd_simular(args) -> int:
    cfg = _config(args)
    fonte, origem = _fonte(args, cfg)
    if origem == "mercado_atual":
        candles = fonte.fetch_candles(cfg.symbol, args.n)
        origem_sim = "historico"  # candles assentados já são passado
    elif origem == "fixture":
        candles = fonte.fetch_candles(cfg.symbol, 10 ** 9)
        origem_sim = "fixture"
    else:
        candles = fonte.fetch_candles(cfg.symbol, args.n)
        origem_sim = "sintetico"
    destino = Path(args.saida) if args.saida else cfg.data_dir / "simulacao"
    relatorio = run_simulation(candles, config=cfg,
                               registry_dir=destino, origem=origem_sim)
    (destino / "relatorio_simulacao.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8")
    _imprimir(relatorio)
    return 0


def cmd_verificar(args) -> int:
    cfg = _config(args)
    registry = SystemRegistry(cfg.data_dir)
    resultado = {"registry": registry.verify(),
                 "ancora": registry.verificar_ancora()}
    _imprimir(resultado)
    ok = resultado["registry"]["ok"] and (
        resultado["ancora"]["ok"]
        or "âncora ausente" in str(resultado["ancora"]["errors"]))
    return 0 if ok else 1


def cmd_backup(args) -> int:
    cfg = _config(args)
    registry = SystemRegistry(cfg.data_dir)
    _imprimir(registry.backup(args.destino))
    return 0


def cmd_restaurar(args) -> int:
    cfg = _config(args)
    registry = SystemRegistry(cfg.data_dir)
    _imprimir(registry.restaurar(args.origem))
    return 0


def cmd_monitorar(args) -> int:
    cfg = _config(args)
    monitor = HealthMonitor(cfg, clock_probe=sondar_relogio_coinbase)
    resultado = monitor.check(
        now=time.time(), registry=SystemRegistry(cfg.data_dir),
        verificar_relogio=True)
    _imprimir(resultado)
    return 2 if resultado["estado"] == "inseguro" else 0


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m sistema",
        description="ORION — sistema integrado de análise/simulação "
                    "(Fase 6). Somente simulação: sem ordens, sem "
                    "corretora, sem dinheiro real.")
    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("--data-dir", metavar="DIR",
                       help="diretório de dados do sistema "
                            "(padrão: ORION_DATA_DIR ou storage/sistema)")
    comum.add_argument("--symbol", metavar="SIMBOLO",
                       help="símbolo (padrão: ETH-USD)")
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("status", parents=[comum],
                       help="snapshot de estado p/ o painel (somente "
                            "leitura)")
    p.set_defaults(func=cmd_status)

    for nome, ajuda, func in (
            ("analisar", "analisa agora e registra a decisão "
                         "(CALL/PUT/AGUARDAR)", cmd_analisar),
            ("simular", "simulação causal em grade sobre os candles "
                        "da fonte", cmd_simular)):
        p = sub.add_parser(nome, parents=[comum], help=ajuda)
        p.add_argument("--fonte", choices=("coinbase", "fixture",
                                           "sintetico"),
                       default="coinbase",
                       help="fonte de candles (padrão: coinbase)")
        p.add_argument("caminho", nargs="?", metavar="CAMINHO",
                       help="arquivo da fixture (só com --fonte fixture)")
        p.add_argument("--seed", type=int, default=42,
                       help="seed da fonte sintética (padrão: 42)")
        p.add_argument("--n", type=int,
                       default=5000 if nome == "simular" else 1000,
                       help="nº de candles (sintético/coinbase)")
        if nome == "analisar":
            p.add_argument("--payout", type=float, default=None,
                           help="payout de cenário (padrão: config, "
                                "0.80)")
        else:
            p.add_argument("--saida", metavar="DIR", default=None,
                           help="diretório do registry da simulação "
                                "(padrão: <data-dir>/simulacao)")
        p.set_defaults(func=func)

    p = sub.add_parser("verificar", parents=[comum],
                       help="verifica integridade do registry e da "
                            "âncora")
    p.set_defaults(func=cmd_verificar)

    p = sub.add_parser("backup", parents=[comum],
                       help="backup do registry com manifesto SHA-256")
    p.add_argument("destino", metavar="DESTINO",
                   help="diretório de destino (deve estar vazio)")
    p.set_defaults(func=cmd_backup)

    p = sub.add_parser("restaurar", parents=[comum],
                       help="restaura backup p/ o data-dir (deve estar "
                            "vazio)")
    p.add_argument("origem", metavar="ORIGEM",
                   help="diretório do backup (com manifesto.json)")
    p.set_defaults(func=cmd_restaurar)

    p = sub.add_parser("monitorar", parents=[comum],
                       help="saúde: relógio, disco, memória, registry")
    p.set_defaults(func=cmd_monitorar)
    return parser


def main(argv=None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (SourceError, RegistryError, ValueError) as exc:
        print(json.dumps({"erro": str(exc),
                          "tipo": type(exc).__name__},
                         ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

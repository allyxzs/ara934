"""CLI do ARA 934: demo, leiloar, grafico, serve (simulação rotulada)."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, demo, grafico_svg, leiloar
from .server import PORTA_PADRAO, servir


def _reais(valor: float) -> str:
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def imprimir_resultado(r: dict) -> None:
    print("ARA 934 — Leilões de Agentes (salão com martelo e placas)")
    print(AVISO)
    print(f"data de referência: {r['data_referencia']}")
    p = r["parametros"]
    print(
        "parâmetros: penalidade_prazo={} bonus_qualidade={} margem_minima={} "
        "passo_pct={} piso_pct={}".format(
            p["penalidade_prazo"], p["bonus_qualidade"], p["margem_minima"],
            p["passo_pct"], p["piso_pct"],
        )
    )
    print("placas:")
    for a in r["agentes"]:
        print(
            f"  placa {a['placa']}: {a['nome']} custo_base={_reais(a['custo_base'])} "
            f"prazo={a['prazo_dias']:g}d qualidade={a['qualidade']:g} "
            f"agressividade={a['agressividade']:g} piso={_reais(a['piso'])}"
        )
    for lote in r["lotes"]:
        print()
        print(f"[{lote['tarefa']}] {lote['titulo']} — formato {lote['formato']}, "
              f"teto {_reais(lote['teto'])}")
        if lote["rodadas"]:
            print(f"  rodadas registradas: {len(lote['rodadas'])}")
        for lance in lote["lances"]:
            print(f"  lance {lance['agente']}: {_reais(lance['lance'])} "
                  f"pontuação {lance['pontuacao']:.2f} ({lance['status']})")
        if lote["alocado"]:
            print(f"  vencedor: {lote['vencedor']} · preço final "
                  f"{_reais(lote['preco_final'])} · pontuação {lote['pontuacao']:.2f} · "
                  f"economia vs teto {_reais(lote['economia_vs_teto'])}")
        else:
            print(f"  sem alocação — {lote['motivo']}")
    resumo = r["resumo"]
    print()
    print(f"resumo: {resumo['alocados']}/{resumo['lotes']} lotes alocados · "
          f"total {_reais(resumo['total_precos_finais'])} · "
          f"economia {_reais(resumo['economia_total_vs_teto'])}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara934",
        description=(
            "ARA 934 — Leilões de Agentes: leilão reverso SIMULADO de tarefas "
            "entre agentes fictícios (inglês, holandês e segundo preço). "
            "Modelo de brinquedo: não aloca tarefas reais nem movimenta dinheiro."
        ),
    )
    parser.add_argument("--version", action="version", version=f"ara934 {__version__}")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("demo", help="três lotes fictícios, um por formato (simulação)")

    p_leil = sub.add_parser(
        "leiloar", help="simula o leilão de um JSON com agentes e tarefas")
    p_leil.add_argument("arquivo", help="JSON de entrada (veja exemplo/leilao.json)")

    p_graf = sub.add_parser("grafico", help="SVG preço final × teto dos lotes da demo")
    p_graf.add_argument("arquivo", nargs="?", help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser("serve", help=f"salão web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(demo())
        elif args.comando == "leiloar":
            with open(args.arquivo, encoding="utf-8") as f:
                entrada = json.load(f)
            imprimir_resultado(leiloar(entrada))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8", newline="\n") as f:
                    f.write(svg)
                print(f"grafico escrito em {args.arquivo}")
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0

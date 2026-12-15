"""CLI do ARA 547 — Acessibilidade."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import analisar_par, auditar_html, demo, grafico_svg, simulacoes
from .server import PORTA, servir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara547",
        description="ARA 547 — Acessibilidade: contraste WCAG e auditoria HTML local.")
    parser.add_argument("--version", action="version",
                        version=f"ara547 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    p = sub.add_parser("contraste", help="razão WCAG entre duas cores")
    p.add_argument("frente"); p.add_argument("fundo")
    p = sub.add_parser("auditar", help="audita um arquivo HTML local")
    p.add_argument("arquivo")
    p = sub.add_parser("grafico", help="gera assets/grafico.svg (ou o arquivo dado)")
    p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    p = sub.add_parser("serve", help=f"sobe a lupa em 127.0.0.1:{PORTA}")
    p.add_argument("--porta", type=int, default=PORTA)
    args = parser.parse_args(argv)

    if args.comando == "demo":
        d = demo()
        print("ARA 547 — Acessibilidade · demo determinística (offline)")
        for par in d["pares"]:
            selo = "✓ AA" if par["aa_normal"] else "✗ AA"
            print(f"  {par['rotulo']:<28} {par['frente']} sobre {par['fundo']}  "
                  f"{par['razao']:.2f}:1  {par['nota']:<12} {selo}")
            if not par["aa_normal"]:
                c = par["correcao_aa"]
                print(f"      correção mínima: {c['cor']} ({c['razao']:.2f}:1, {c['ajuste']})")
        a = d["auditoria"]
        print(f"\nAuditoria da página de exemplo: nota {a['nota']}/100, "
              f"{a['erros']} erros, {a['avisos']} avisos")
        for achado in a["achados"]:
            print(f"  [{achado['nivel']}] {achado['regra']}: {achado['detalhe']}")
        leg = a["legibilidade"]
        print(f"Legibilidade: índice {leg['indice']} ({leg['faixa']}), "
              f"{leg['palavras']} palavras em {leg['frases']} frases")
        print("\nSimulação de daltonismo do botão azul (#ffffff sobre #1d6fb8):")
        for tipo, s in d["simulacao_botao"].items():
            print(f"  {tipo:<14} {s['frente']} sobre {s['fundo']}  {s['razao']:.2f}:1")
        return 0
    if args.comando == "contraste":
        try:
            resultado = analisar_par(args.frente, args.fundo)
            resultado["simulacoes"] = simulacoes(args.frente, args.fundo)
        except ValueError as exc:
            print(f"erro: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return 0
    if args.comando == "auditar":
        caminho = Path(args.arquivo)
        if not caminho.exists():
            print(f"erro: arquivo não encontrado: {caminho}", file=sys.stderr)
            return 2
        resultado = auditar_html(caminho.read_text(encoding="utf-8", errors="replace"))
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return 0
    if args.comando == "grafico":
        destino = Path(args.arquivo)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(grafico_svg(), encoding="utf-8")
        print(f"gráfico escrito em {destino}")
        return 0
    if args.comando == "serve":
        servir(args.porta)
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Run python -m analysis from the repository root."""

import argparse
import csv
import sys

from .audit import RAIZ, carregar
from .summary import gravar, resumir


def main() -> int:
    """Validate the 2024 results and write both reports unless --check is set."""
    parser = argparse.ArgumentParser(
        prog="python -m analysis",
        description="Validate the paper's metrics and summarize the 2024 test results.",
        add_help=False,
    )
    parser.add_argument("-h", "--help", "--ajuda", action="help", help="Show this help and exit.")
    parser.add_argument(
        "--check", "--verificar", dest="verificar", action="store_true",
        help="Validate the results without writing files.",
    )
    opcoes = parser.parse_args()
    try:
        dados = carregar()
        resumo = resumir(dados)
        print(
            f"Validated {len(dados.macro)} aggregate rows, "
            f"{len(dados.locais)} site-level rows and {len(resumo)} final comparisons."
        )
        if not opcoes.verificar:
            gravar(resumo, RAIZ / "build" / "analysis")
            print("Wrote build/analysis/summary.csv and build/analysis/summary.md.")
    except (ValueError, OSError, csv.Error) as erro:
        print(f"Analysis failed — {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

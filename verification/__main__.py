"""Audit the data and paper tables offline using only the Python standard library."""

import csv
import sys
from pathlib import Path

from .paper import conferir_artigos
from .evidence import reconstruir
from .integrity import conferir_hashes
from .series import conferir_protocolo, conferir_series


def main() -> int:
    """Check the sources, rebuild the metric tables and verify both manuscripts offline."""
    raiz = Path(__file__).resolve().parents[1]
    try:
        arquivos = conferir_hashes(raiz)
        print(f"Verified the integrity of {arquivos} reference files.")
        dias, horas = conferir_series(raiz)
        conferir_protocolo(raiz)
        print(f"Checked {dias} daily and {horas} hourly records, data splits and scaling.")
        dados = reconstruir(raiz, raiz / "build/subset")
        print(f"Rebuilt the exact subset in build/subset — {len(dados.macro)} aggregate "
              f"rows and {len(dados.locais)} site-level rows.")
        n = conferir_artigos(raiz, dados)
        print(f"Verified {n} values in Tables 6–10 across both manuscripts.")
    except (OSError, ValueError, KeyError, csv.Error, EOFError, ArithmeticError) as erro:
        print(f"Verification failed — {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

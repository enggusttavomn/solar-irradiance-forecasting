"""Auditoria local, sem pacotes externos, da coleta até as tabelas do artigo."""

import csv
import sys
from pathlib import Path

from .artigo import conferir_artigos
from .evidencias import reconstruir
from .integridade import conferir_hashes
from .series import conferir_protocolo, conferir_series


def main() -> int:
    raiz = Path(__file__).resolve().parents[1]
    try:
        arquivos = conferir_hashes(raiz)
        print(f"Integridade confirmada para {arquivos} arquivos de referência.")
        dias, horas = conferir_series(raiz)
        conferir_protocolo(raiz)
        print(f"{dias} registros diários e {horas} horários. Séries, cortes e escalas conferidos.")
        dados = reconstruir(raiz, raiz / "build/recorte")
        print(f"Recorte idêntico em build/recorte — {len(dados.macro)} linhas macro "
              f"e {len(dados.locais)} locais.")
        n = conferir_artigos(raiz, dados)
        print(f"{n} valores conferidos nas tabelas 6 a 10 dos dois manuscritos.")
    except (OSError, ValueError, KeyError, csv.Error, EOFError, ArithmeticError) as erro:
        print(f"Verificação interrompida — {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

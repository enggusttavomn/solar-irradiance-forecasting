"""Execute com python -m analise a partir da raiz do repositório."""

import argparse
import csv
import sys

from .auditoria import RAIZ, carregar
from .resumo import gravar, resumir


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python -m analise",
        description="Valida as métricas do artigo e gera o resumo do teste de 2024.",
        add_help=False,
    )
    parser.add_argument("-h", "--ajuda", "--help", action="help", help="Mostra esta ajuda.")
    parser.add_argument(
        "--verificar", action="store_true", help="Valida os resultados sem gravar arquivos."
    )
    opcoes = parser.parse_args()
    try:
        dados = carregar()
        resumo = resumir(dados)
        print(
            f"Validação concluída para {len(dados.macro)} linhas macro, "
            f"{len(dados.locais)} linhas locais e {len(resumo)} comparações finais."
        )
        if not opcoes.verificar:
            gravar(resumo, RAIZ / "build" / "analise")
            print("Resumos gravados em build/analise/resumo.csv e build/analise/resumo.md.")
    except (ValueError, OSError, csv.Error) as erro:
        print(f"Falha na análise — {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

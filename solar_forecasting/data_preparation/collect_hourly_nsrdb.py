"""Fetch public hourly NSRDB irradiance series from the command line."""

from __future__ import annotations


# Direct execution requires the repository root on the import path.
import sys as _sys
from pathlib import Path as _Path

_RAIZ_REPOSITORIO = _Path(__file__).resolve().parents[2]
if str(_RAIZ_REPOSITORIO) not in _sys.path:
    _sys.path.insert(0, str(_RAIZ_REPOSITORIO))

import argparse

from solar_forecasting.data_preparation.hourly_nsrdb import PASTA_HORARIA_PADRAO, coletar_periodo_horario


def main() -> None:
    """Download each year in the inclusive date range and print its output path."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inicio", type=int, default=2019)
    parser.add_argument("--fim", type=int, default=2024)
    parser.add_argument("--saida", default=str(PASTA_HORARIA_PADRAO))
    parser.add_argument("--sobrescrever", action="store_true")
    args = parser.parse_args()
    if args.fim < args.inicio:
        parser.error("--fim deve ser maior ou igual a --inicio.")

    caminhos = coletar_periodo_horario(
        range(args.inicio, args.fim + 1),
        pasta_saida=args.saida,
        sobrescrever=args.sobrescrever,
    )
    for caminho in caminhos:
        print(caminho)


if __name__ == "__main__":
    main()

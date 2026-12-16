"""Collect daily weather observations for the case studies in the unified paper."""

from __future__ import annotations


# Direct execution requires the repository root on the import path.
import sys as _sys
from pathlib import Path as _Path

_RAIZ_REPOSITORIO = _Path(__file__).resolve().parents[2]
if str(_RAIZ_REPOSITORIO) not in _sys.path:
    _sys.path.insert(0, str(_RAIZ_REPOSITORIO))

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from solar_forecasting.data_preparation.weather_context import LIMIAR_CHUVA_MM_DIA, LIMIAR_MUITO_NUBLADO_PERCENTUAL, PARAMETROS_POWER, coletar_contexto_meteorologico


def executar(
    *,
    inicio: str,
    fim: str,
    pasta_cache: str | Path,
    saida: str | Path,
    atualizar: bool = False,
) -> tuple[Path, Path]:
    """Save the weather table and a manifest recording its sources and thresholds."""
    tabela, proveniencia = coletar_contexto_meteorologico(
        inicio=inicio,
        fim=fim,
        pasta_cache=pasta_cache,
        atualizar=atualizar,
    )
    destino = Path(saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(destino, index=False, date_format="%Y-%m-%d")
    manifesto = destino.with_name(f"{destino.stem}_manifesto.json")
    manifesto.write_text(
        json.dumps(
            {
                "gerado_utc": datetime.now(timezone.utc).isoformat(),
                "periodo": {"inicio": inicio, "fim": fim},
                "parametros": list(PARAMETROS_POWER),
                "criterios_predeclarados": {
                    "chuva_relevante_mm_dia": LIMIAR_CHUVA_MM_DIA,
                    "muito_nublado_percentual": LIMIAR_MUITO_NUBLADO_PERCENTUAL,
                    "adverso": "chuva_relevante OU muito_nublado",
                },
                "uso_no_modelo": False,
                "uso": "contexto pos-hoc da analise de erros",
                "linhas": int(len(tabela)),
                "sha256_csv": hashlib.sha256(destino.read_bytes()).hexdigest(),
                "consultas": proveniencia,
            },
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    return destino, manifesto


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Coleta precipitação e nebulosidade diárias da NASA POWER."
    )
    parser.add_argument("--inicio", default="2024-01-01")
    parser.add_argument("--fim", default="2024-12-31")
    parser.add_argument(
        "--cache", type=Path, default=Path("data/external/nasa_power")
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=Path(
            "results/unified_paper/contexto_meteorologico_2024.csv"
        ),
    )
    parser.add_argument("--atualizar", action="store_true")
    args = parser.parse_args()
    for caminho in executar(
        inicio=args.inicio,
        fim=args.fim,
        pasta_cache=args.cache,
        saida=args.saida,
        atualizar=args.atualizar,
    ):
        print(caminho)


if __name__ == "__main__":
    main()

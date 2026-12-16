"""Locate local inputs for forecasting scripts."""

from __future__ import annotations

from pathlib import Path

from solar_forecasting.utils.config import PASTA_DADOS_BRUTOS, PASTA_DADOS_PROCESSADOS, criar_pastas


def localizar_arquivo_dados(
    diretorios: tuple[Path, ...] = (PASTA_DADOS_BRUTOS, PASTA_DADOS_PROCESSADOS),
    extensoes: tuple[str, ...] = ("*.csv", "*.xlsx", "*.xls", "*.parquet"),
) -> Path | None:
    """Search recursively for a tabular GHI file, or return None if none is available.

    The default order favors raw daily site observations. Pass an explicit
    --data-path to the calling script to make the choice reproducible.
    """
    candidatos: list[Path] = []

    # Collect all supported formats before ranking files across directories.
    for diretorio in diretorios:
        if not diretorio.exists():
            continue
        for extensao in extensoes:
            candidatos.extend(diretorio.rglob(extensao))

    if not candidatos:
        return None

    # False sorts before True. Keep the raw data and site preferences consistent
    # across old and new checkouts.
    return sorted(
        candidatos,
        key=lambda path: (
            not {"raw", "brutos"}.intersection(part.lower() for part in path.parent.parts),
            "ghi_diario" not in path.name.lower(),
            not {"ev_sites", "localidades_ev"}.intersection(part.lower() for part in path.parent.parts),
            "ghi_features" in path.name.lower(),
            "ghi" not in path.name.lower(),
            path.name.lower(),
        ),
    )[0]


# Re-export the directory initializer for older callers.
__all__ = ["criar_pastas", "localizar_arquivo_dados"]

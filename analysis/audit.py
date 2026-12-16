"""Check cumulative errors for the retrospective 2024 test against the study protocol."""

import csv
from collections.abc import Iterable, Mapping
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path
from typing import NamedTuple

# These identifiers must match the original CSV fields in both language editions.
MODELOS = ("TimesNet", "Persistencia", "Sazonal ingenuo", "Transformer", "LSTM")
VARIANTES = ("sem_quantizacao", "q64", "q128", "q256")
# A cumulative horizon h covers forecast steps 1 through h.
# The one-month task and the first step of the six-month task use separate fits.
HORIZONTES = {
    "hourly_72_extension": (24, 48, 72),
    "daily_30": (1, 3, 7, 14, 30),
    "monthly_1": (1,),
    "monthly_6": (1, 3, 6),
}
ORIGENS_POR_LOCAL = {
    "hourly_72_extension": 363,
    "daily_30": 337,
    "monthly_1": 12,
    "monthly_6": 7,
}
LOCALIDADES = (
    "BMW San Luis Potosi",
    "BYD Camacari",
    "Ford Rouge Electric Vehicle Center",
    "GM Factory Zero",
    "Hyundai Metaplant Georgia",
    "Lucid AMP 1 Casa Grande",
    "Rivian Normal",
    "Tesla Fremont Factory",
    "Tesla Gigafactory Nevada",
    "Tesla Gigafactory Texas",
)
RAIZ = Path(__file__).resolve().parents[1]
_METRICAS = ("MAE_wm2", "MSE_w2m4", "RMSE_wm2", "nRMSE", "R2")
_COMUNS = {"tarefa", "horizonte", "variante", "modelo", "regime", "particao", *_METRICAS}
_MACRO = _COMUNS | {"N_localidades", "N_pontos", "N_origens"}
_LOCAIS = _COMUNS | {"localidade", "tipo_horizonte", "fonte"}

Linha = Mapping[str, str]
Chave = tuple[str, str, int, str]  # input precision, task, cumulative horizon, model
ChaveLocal = tuple[str, str, int, str, str]  # same key plus the site


class Metricas(NamedTuple):
    """Store MAE and RMSE in W/m², MSE in (W/m²)², and dimensionless nRMSE and R²."""

    mae: float
    mse: float
    rmse: float
    nrmse: float
    r2: float


class Dados(NamedTuple):
    """Index the site averages and the underlying site metrics by the same forecast settings."""

    macro: dict[Chave, Metricas]
    locais: dict[ChaveLocal, Metricas]


def _chave(linha: Linha, campos: set[str]) -> Chave:
    """Accept only complete records from the main 2024 test under a known forecast setting."""
    if linha.keys() != campos or any(not valor for valor in linha.values()):
        raise ValueError("Missing, empty or unexpected fields")
    if linha["regime"] != "atual" or linha["particao"] != "teste":
        raise ValueError("Expected the test partition of the current regime")
    variante, tarefa, modelo = linha["variante"], linha["tarefa"], linha["modelo"]
    horizonte = int(linha["horizonte"])
    if (
        variante not in VARIANTES
        or modelo not in MODELOS
        or horizonte not in HORIZONTES.get(tarefa, ())
    ):
        raise ValueError(f"Unsupported settings {(variante, tarefa, horizonte, modelo)}")
    return variante, tarefa, horizonte, modelo


def _metricas(linha: Linha) -> Metricas:
    """Check that all five scores are finite and satisfy their mathematical bounds."""
    m = Metricas(*(float(linha[nome]) for nome in _METRICAS))
    if not all(map(isfinite, m)):
        raise ValueError("Non-finite metric")
    # R² can be negative. The CSV stores nRMSE as a ratio.
    if min(m.mae, m.mse, m.rmse, m.nrmse) < 0 or m.r2 > 1 or m.mae > m.rmse:
        raise ValueError("Metric outside its valid range")
    return m


def _conferir_contagens(linha: Linha, chave: Chave) -> None:
    """Count all steps from 1 through the specified horizon at every forecast origin."""
    _, tarefa, horizonte, _ = chave
    n = len(LOCALIDADES)
    origens = ORIGENS_POR_LOCAL[tarefa] * n
    esperado = {"N_localidades": n, "N_origens": origens, "N_pontos": horizonte * origens}
    for campo, valor in esperado.items():
        if int(linha[campo]) != valor:
            raise ValueError(f"{campo} should equal {valor} for {chave}")


def _conferir_local(linha: Linha, chave: Chave, m: Metricas) -> None:
    """Check the site, the RMSE identity and the provenance of a cumulative score."""
    if linha["localidade"] not in LOCALIDADES or linha["tipo_horizonte"] != "cumulativo":
        raise ValueError("Unknown site or non-cumulative horizon")
    if not isclose(m.rmse, sqrt(m.mse), rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError("Site RMSE differs from the square root of site MSE")
    # The source field identifies an archived file. Its original path need not exist locally.
    variante, tarefa, _, modelo = chave
    grupo = "variantes" if modelo == "TimesNet" else modelo.lower().replace(" ", "_")
    if f"/{tarefa}/{grupo}/{variante}/" not in linha["fonte"]:
        raise ValueError(f"Source does not match {chave}")


def validar(macro: Iterable[Linha], locais: Iterable[Linha]) -> Dados:
    """Validate the two CSV inputs and recompute each published macro average.

    Each of the ten sites has equal weight. Macro-RMSE is the mean of the
    ten site RMSEs. Taking the square root of macro-MSE would give a
    different statistic whenever site RMSEs differ.
    """
    medias: dict[Chave, Metricas] = {}
    pontos: dict[ChaveLocal, Metricas] = {}
    for numero, linha in enumerate(macro, start=2):
        try:
            chave = _chave(linha, _MACRO)
            if chave in medias:
                raise ValueError(f"Duplicate key {chave}")
            _conferir_contagens(linha, chave)
            medias[chave] = _metricas(linha)
        except ValueError as erro:
            raise ValueError(f"macro_metrics.csv, row {numero} — {erro}") from erro

    for numero, linha in enumerate(locais, start=2):
        try:
            chave = _chave(linha, _LOCAIS)
            local = (*chave, linha["localidade"])
            if local in pontos:
                raise ValueError(f"Duplicate key {local}")
            valores = _metricas(linha)
            _conferir_local(linha, chave, valores)
            pontos[local] = valores
        except ValueError as erro:
            raise ValueError(f"site_metrics.csv, row {numero} — {erro}") from erro

    # All keys are valid and unique, so matching the expected counts proves complete coverage.
    esperadas = len(MODELOS) * len(VARIANTES) * sum(map(len, HORIZONTES.values()))
    if len(medias) != esperadas or len(pontos) != esperadas * len(LOCALIDADES):
        raise ValueError(
            f"Incomplete grid with {len(medias)}/{esperadas} aggregate rows and "
            f"{len(pontos)}/{esperadas * len(LOCALIDADES)} site rows"
        )
    for chave, publicado in medias.items():
        valores_locais = [pontos[(*chave, lugar)] for lugar in LOCALIDADES]
        for i, coluna in enumerate(_METRICAS):
            media = fsum(m[i] for m in valores_locais) / len(LOCALIDADES)
            if not isclose(media, publicado[i], rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"{coluna} differs from the site mean for {chave}")
    return Dados(medias, pontos)


def _ler(arquivo: Path, campos: set[str]) -> Iterable[Linha]:
    """Reject missing, extra or duplicate columns before reading the observations."""
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        leitor = csv.DictReader(entrada, strict=True)
        nomes = leitor.fieldnames or []
        if len(nomes) != len(campos) or set(nomes) != campos:
            raise ValueError(f"Unexpected header in {arquivo.name}")
        yield from leitor


def carregar(pasta: Path = RAIZ / "results") -> Dados:
    """Read and cross-check the aggregate and site-level results for the paper."""
    return validar(
        _ler(pasta / "macro_metrics.csv", _MACRO),
        _ler(pasta / "site_metrics.csv", _LOCAIS),
    )

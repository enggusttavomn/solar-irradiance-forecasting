"""Prepare daily and monthly global horizontal irradiance (GHI) for forecasting.

Read a local table or collect an NSRDB series, clean the observations and average them
at the requested frequency. Estimate the scales from training observations alone, then
build lagged features and next-period targets.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from solar_forecasting.utils.config import PASTA_DADOS_BRUTOS, PASTA_DADOS_PROCESSADOS
from solar_forecasting.data_preparation.features import criar_features_temporais
from solar_forecasting.utils.helpers import localizar_arquivo_dados


# Candidate timestamp columns in order of preference.
DATE_CANDIDATES = (
    "data",
    "date",
    "datetime",
    "timestamp",
    "time",
    "ds",
)

# Common labels for global horizontal irradiance.
GHI_CANDIDATES = (
    "ghi",
    "global_horizontal_irradiance",
    "global horizontal irradiance",
    "irradiancia_global_horizontal",
    "irradiancia global horizontal",
    "global_horizontal",
)

# Record the source settings in each CSV so the site validator can verify its provenance.
NSRDB_API_URL = (
    "https://developer.nlr.gov/api/nsrdb/v2/solar/"
    "nsrdb-GOES-aggregated-v4-0-0-download.csv"
)
NSRDB_DATA_QUERY_URL = "https://developer.nlr.gov/api/solar/nsrdb_data_query.json"
NSRDB_DATASET = "nsrdb-GOES-aggregated-v4-0-0"
NSRDB_PRODUCT = "GOES Aggregated PSM v4"
NSRDB_SOURCE = "NLR/NSRDB"
NSRDB_GHI_UNIT = "W/m2"
NSRDB_DAILY_AGGREGATION = "media_diaria"
FREQUENCIAS_MODELAGEM = {"diaria", "mensal"}


@dataclass
class PreparationResult:
    """Store the aligned examples and the fitted transformations for one series.

    The first ``train_size`` rows of ``dados_modelagem`` form the training set. Select
    the model inputs with ``feature_columns``. The ``quantization_params`` describe the
    training range in physical units, even when only the audit column is quantized. The
    ``normalization_params`` and ``target_transform`` describe the scale used by the
    model.
    """

    dados_modelagem: pd.DataFrame
    feature_columns: list[str]
    train_size: int
    quantization_params: dict[str, float]
    normalization_params: dict[str, float]
    target_transform: str = "continuo_minmax"


def _normalizar_nome_coluna(column: str) -> str:
    """Standardize a column name for matching while preserving the original label."""
    return str(column).strip().lower().replace("-", "_")


def detectar_colunas(df: pd.DataFrame) -> tuple[str | None, str]:
    """Identify the date and GHI columns in a table from a file or the API.

    Return the original column labels. A missing date label can be resolved from a
    DatetimeIndex when cleaning the series.
    """
    # Keep the original label for each normalized lookup key.
    normalized = {_normalizar_nome_coluna(col): col for col in df.columns}

    # Candidate order breaks ties between plausible date columns.
    date_col = None
    for candidate in DATE_CANDIDATES:
        if candidate in normalized:
            date_col = normalized[candidate]
            break

    # Try exact GHI labels first.
    ghi_col = None
    for candidate in GHI_CANDIDATES:
        if candidate in normalized:
            ghi_col = normalized[candidate]
            break

    # Next, look for GHI within a longer column name.
    if ghi_col is None:
        for normalized_name, original_name in normalized.items():
            if "ghi" in normalized_name:
                ghi_col = original_name
                break

    # Fall back to the sole numeric column when no GHI label matches.
    if ghi_col is None:
        numeric_columns = df.select_dtypes(include="number").columns.tolist()
        if len(numeric_columns) == 1:
            ghi_col = numeric_columns[0]

    if ghi_col is None:
        raise ValueError(
            "Nao foi possivel detectar a coluna de GHI. Use uma coluna chamada "
            "'ghi' ou informe uma serie com apenas uma coluna numerica."
        )

    return date_col, ghi_col


def limpar_serie_ghi(df: pd.DataFrame) -> pd.DataFrame:
    """Return a chronological daily series with columns ``data`` and ``ghi``.

    Discard missing dates, missing measurements and negative irradiance before
    calculating the daily means.
    """
    # Keep the source table intact for the caller.
    df = df.copy()
    date_col, ghi_col = detectar_colunas(df)

    # Accept timestamps from either a column or a DatetimeIndex.
    if date_col is None:
        if isinstance(df.index, pd.DatetimeIndex):
            df = df.reset_index().rename(columns={df.index.name or "index": "data"})
            date_col = "data"
        else:
            raise ValueError(
                "Nao foi encontrada coluna de data. Use nomes como data, date, "
                "datetime, timestamp ou ds."
            )

    # Mark invalid dates and nonnumeric measurements as missing.
    cleaned = pd.DataFrame(
        {
            "data": pd.to_datetime(df[date_col], errors="coerce", utc=True).dt.tz_convert(None),
            "ghi": pd.to_numeric(df[ghi_col], errors="coerce"),
        }
    )
    # Lags, rolling windows and the training split require chronological order.
    cleaned = cleaned.dropna(subset=["data", "ghi"]).sort_values("data")
    cleaned = cleaned[cleaned["ghi"] >= 0]
    cleaned = cleaned.drop_duplicates(subset=["data"], keep="last")
    cleaned = cleaned.reset_index(drop=True)

    if cleaned.empty:
        raise ValueError("A serie de GHI ficou vazia apos a limpeza dos dados.")

    # Downstream aggregation assumes one observation per day.
    return garantir_resolucao_diaria(cleaned)


def garantir_resolucao_diaria(df: pd.DataFrame) -> pd.DataFrame:
    """Compute mean GHI for each observed day in a cleaned series."""
    # Averaging preserves the irradiance unit W/m². Integrating over time would yield energy per
    # unit area.
    diario = (
        df.set_index("data")[["ghi"]]
        .resample("D")
        .mean()
        .dropna(subset=["ghi"])
        .reset_index()
    )
    return diario


def garantir_resolucao_mensal(df: pd.DataFrame) -> pd.DataFrame:
    """Average daily GHI by calendar month and label each mean at month-end."""
    mensal = (
        df.set_index("data")[["ghi"]]
        .resample("ME")
        .mean()
        .dropna(subset=["ghi"])
        .reset_index()
    )
    return mensal


def calcular_estatisticas_ghi_horario(df: pd.DataFrame) -> dict[str, float | str]:
    """Compute the hourly mean, standard deviation and coefficient of variation.

    Calculate these statistics before daily averaging so the variability includes the
    diurnal cycle.
    """
    date_col, ghi_col = detectar_colunas(df)
    if date_col is None:
        if isinstance(df.index, pd.DatetimeIndex):
            datas = pd.Series(df.index, index=df.index)
        else:
            raise ValueError("Nao foi encontrada coluna de data para estatisticas horarias.")
    else:
        datas = pd.to_datetime(df[date_col], errors="coerce")

    ghi = pd.to_numeric(df[ghi_col], errors="coerce")
    valido = datas.notna() & ghi.notna() & (ghi >= 0)
    datas_validas = datas.loc[valido].sort_values()
    ghi_valido = ghi.loc[datas_validas.index].astype(float)

    if ghi_valido.empty:
        return {
            "ghi_horario_media": float("nan"),
            "ghi_horario_sigma": float("nan"),
            "ghi_horario_cov": float("nan"),
            "ghi_horario_cov_percentual": float("nan"),
            "ghi_horario_observacoes": 0.0,
            "ghi_horario_fonte_estatistica": "indisponivel",
        }

    deltas = datas_validas.diff().dropna()
    intervalo_mediano_horas = deltas.median() / pd.Timedelta(hours=1) if not deltas.empty else float("nan")
    fonte = "horaria" if pd.notna(intervalo_mediano_horas) and intervalo_mediano_horas <= 1.5 else "nao_horaria"

    media = float(ghi_valido.mean())
    sigma = float(ghi_valido.std(ddof=0))
    cov = float("nan") if np.isclose(media, 0.0) else sigma / media
    return {
        "ghi_horario_media": media,
        "ghi_horario_sigma": sigma,
        "ghi_horario_cov": cov,
        "ghi_horario_cov_percentual": cov * 100 if not np.isnan(cov) else float("nan"),
        "ghi_horario_observacoes": float(len(ghi_valido)),
        "ghi_horario_intervalo_mediano_horas": float(intervalo_mediano_horas),
        "ghi_horario_fonte_estatistica": fonte,
    }


def _read_data_file(path: Path) -> pd.DataFrame:
    """Select the pandas reader from the file extension."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    if suffix == ".parquet":
        return pd.read_parquet(path)
    raise ValueError(f"Formato de arquivo nao suportado: {path}")


def validar_proveniencia_localidades_ev(df: pd.DataFrame, path: Path) -> None:
    """Check site metadata before processing a single official GHI series.

    The full audit in ``solar_forecasting/experiments/train_all_sites.py`` also checks
    temporal coverage, coordinates and file hashes. User-supplied tables outside the
    site directory can use their own metadata.
    """
    # Restrict the official metadata checks to the ten plant sites.
    if not {"ev_sites", "localidades_ev"}.intersection(part.lower() for part in path.parts):
        return

    # These fields identify the data source, sampling interval and physical unit.
    colunas_obrigatorias = {
        "localidade",
        "pais",
        "fonte_dados",
        "produto_dados",
        "endpoint_api",
        "intervalo_minutos",
        "agregacao",
        "unidade_ghi",
    }
    faltantes = sorted(colunas_obrigatorias - set(df.columns))
    if faltantes:
        raise ValueError(
            "CSV em data/raw/ev_sites sem proveniencia NLR/NSRDB "
            f"validavel. Colunas ausentes: {', '.join(faltantes)}."
        )

    # Older synthetic series used latitude and longitude as the site name.
    localidades = df["localidade"].dropna().astype(str).unique().tolist()
    if any(valor.startswith("lat_") and "_lon_" in valor for valor in localidades):
        raise ValueError(
            "CSV em data/raw/ev_sites parece sintetico "
            "(campo localidade no formato lat_*_lon_*). "
            "Execute solar_forecasting/experiments/train_all_sites.py --forcar-download."
        )

    # Require a consistent NSRDB source across the file.
    fontes = set(df["fonte_dados"].dropna().astype(str).unique().tolist())
    if fontes != {NSRDB_SOURCE}:
        raise ValueError(
            f"CSV em data/raw/ev_sites deve ter fonte_dados={NSRDB_SOURCE}. "
            "Execute solar_forecasting/experiments/train_all_sites.py --forcar-download."
        )


def encontrar_arquivo_ghi() -> Path | None:
    """Locate a GHI input using the shared data search routine."""
    return localizar_arquivo_dados()


@lru_cache(maxsize=32)
def consultar_anos_disponiveis_nsrdb(
    lat: float,
    lon: float,
    api_key: str,
    timeout: int = 60,
) -> tuple[int, ...]:
    """Look up published years for GOES Aggregated PSM v4 at a site.

    Cache identical queries during a run to avoid repeated API calls for the same
    coordinates and credentials.
    """
    # Offline preparation does not require the HTTP client.
    import requests

    # The API expects WKT points with longitude first.
    response = requests.get(
        NSRDB_DATA_QUERY_URL,
        params={
            "api_key": api_key,
            "wkt": f"POINT({lon:.4f} {lat:.4f})",
        },
        timeout=timeout,
    )
    # Check HTTP status before decoding the response.
    response.raise_for_status()
    payload = response.json()

    if payload.get("errors"):
        raise RuntimeError(
            "A consulta de disponibilidade do NSRDB retornou erros: "
            + "; ".join(map(str, payload["errors"]))
        )

    # A site can appear in several products. Select the one used in the thesis.
    for dataset in payload.get("outputs", []):
        if dataset.get("name") == NSRDB_DATASET:
            years = sorted(
                int(year)
                for year in dataset.get("availableYears", [])
                if str(year).isdigit()
            )
            if years:
                return tuple(years)

    raise RuntimeError(
        "O produto GOES Aggregated PSM v4 nao esta disponivel para as coordenadas "
        f"({lat}, {lon})."
    )


def coletar_ghi_nrel(
    lat: float = 25.7617,
    lon: float = -80.1918,
    start_year: int = 2019,
    end_year: int = 2024,
    inter: int = 60,
    city: str = "Miami",
    pais: str | None = None,
    endereco: str | None = None,
    fonte_localidade: str | None = None,
    fonte_coordenadas: str | None = None,
    metodo_coordenadas: str | None = None,
    osm_elemento: str | None = None,
    output_path: str | Path | None = None,
) -> pd.DataFrame:
    """Collect daily mean GHI from the NSRDB API through pvlib.

    Request ``lat`` and ``lon`` for all years from ``start_year`` through ``end_year``.
    The sampling interval ``inter`` is in minutes and defaults to 60. Average samples
    across each local day, including nighttime, to retain units of W/m².

    The returned table includes ``data``, ``ghi`` and source metadata. Record the plant
    name, country, address, coordinate sources, lookup method and OpenStreetMap
    identifier when available. Set ``output_path`` to save the daily CSV.
    """
    # Load API credentials from the environment.
    load_dotenv()
    api_key = os.getenv("NREL_API_KEY")
    email = os.getenv("NREL_EMAIL")

    if not api_key or not email:
        raise RuntimeError(
            "Nenhum arquivo de dados foi encontrado e as variaveis NREL_API_KEY "
            "e NREL_EMAIL nao estao configuradas no .env."
        )

    # Import retrieval dependencies only when a download is needed.
    try:
        import pvlib
        import requests
    except ImportError as exc:
        raise RuntimeError(
            "Nenhum arquivo de dados foi encontrado. Instale pvlib para coletar "
            "dados automaticamente pela API NLR."
        ) from exc

    # Check publication dates before downloading so a missing year cannot silently shorten the
    # requested interval.
    anos_solicitados = list(range(start_year, end_year + 1))
    anos_disponiveis = consultar_anos_disponiveis_nsrdb(
        round(lat, 4),
        round(lon, 4),
        api_key,
    )
    anos_indisponiveis = sorted(set(anos_solicitados) - set(anos_disponiveis))
    if anos_indisponiveis:
        raise ValueError(
            "Os anos solicitados ainda nao estao publicados no "
            f"{NSRDB_PRODUCT}: {anos_indisponiveis}. "
            f"Ultimo ano disponivel para esta coordenada: {max(anos_disponiveis)}."
        )

    # The API serves one year per request.
    frames = []
    metadata_by_year = []
    hourly_frames = []
    for index, year in enumerate(anos_solicitados):
        # Allow up to three attempts for transient network errors.
        for attempt in range(3):
            try:
                df_year, metadata = pvlib.iotools.get_nsrdb_psm4_aggregated(
                    lat,
                    lon,
                    api_key,
                    email,
                    year=str(year),
                    time_step=inter,
                    parameters=("ghi",),
                    leap_day=True,
                    utc=False,
                    url=NSRDB_API_URL,
                    timeout=120,
                )
                break
            except requests.RequestException:
                if attempt == 2:
                    raise
                # Wait one second before the first retry and two before the second.
                time.sleep(2 ** attempt)

        # Retain the original measurements for variability estimates. The daily average includes
        # nighttime hours.
        hourly_frames.append(df_year[["ghi"]])
        daily = df_year[["ghi"]].resample("D").mean()
        # Drop the time zone while preserving local dates from the utc=False query.
        if daily.index.tz is not None:
            daily.index = daily.index.tz_localize(None)
        daily.index.name = "data"
        frames.append(daily)
        metadata_by_year.append(metadata)
        # Space requests apart to limit the load on the API.
        if index < len(anos_solicitados) - 1:
            time.sleep(1.1)

    # Combine the annual records before computing statistics for the full period.
    ghi_daily = pd.concat(frames).reset_index()
    estatisticas_horarias = calcular_estatisticas_ghi_horario(pd.concat(hourly_frames))
    ghi_daily = limpar_serie_ghi(ghi_daily)

    # Record the requested plant location and how it was established.
    ghi_daily["localidade"] = city
    if pais is not None:
        ghi_daily["pais"] = pais
    ghi_daily["lat"] = lat
    ghi_daily["lon"] = lon
    ghi_daily["endereco_localidade"] = endereco
    ghi_daily["fonte_localidade"] = fonte_localidade
    ghi_daily["fonte_coordenadas"] = fonte_coordenadas
    ghi_daily["metodo_coordenadas"] = metodo_coordenadas
    ghi_daily["osm_elemento"] = osm_elemento
    ghi_daily["ano"] = pd.to_datetime(ghi_daily["data"]).dt.year

    # Preserve the data product, query settings and GHI unit.
    ghi_daily["fonte_dados"] = NSRDB_SOURCE
    ghi_daily["produto_dados"] = NSRDB_PRODUCT
    # Product versions can differ by year. List each distinct version once in a stable order.
    ghi_daily["versao_dados"] = ";".join(
        sorted(
            {
                str(metadata.get("Version", "desconhecida"))
                for metadata in metadata_by_year
            }
        )
    )
    ghi_daily["endpoint_api"] = NSRDB_API_URL
    ghi_daily["intervalo_minutos"] = inter
    ghi_daily["agregacao"] = NSRDB_DAILY_AGGREGATION
    ghi_daily["unidade_ghi"] = NSRDB_GHI_UNIT
    # The NSRDB grid point can differ from the requested plant coordinates. Retain both
    # locations for reproducibility.
    ghi_daily["lat_grade_nsrdb"] = metadata_by_year[0].get("latitude")
    ghi_daily["lon_grade_nsrdb"] = metadata_by_year[0].get("longitude")
    ghi_daily["site_id_nsrdb"] = metadata_by_year[0].get("Location ID")
    ghi_daily["source_nsrdb"] = metadata_by_year[0].get("Source")
    ghi_daily["timezone_nsrdb"] = metadata_by_year[0].get("Time Zone")
    ghi_daily["elevacao_grade_m"] = metadata_by_year[0].get("altitude")
    ghi_daily["ghi_unidade_api"] = metadata_by_year[0].get("GHI Units")
    for coluna, valor in estatisticas_horarias.items():
        ghi_daily[coluna] = valor
    # Record the retrieval time in UTC.
    ghi_daily["data_coleta_utc"] = datetime.now(timezone.utc).isoformat()

    # Replace the destination only after the temporary CSV is complete.
    if output_path is None:
        output_path = PASTA_DADOS_BRUTOS / "ghi_diario.csv"
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_suffix(output_path.suffix + ".tmp")
    ghi_daily.to_csv(temporary_path, index=False, lineterminator="\n")
    temporary_path.replace(output_path)
    return ghi_daily


def carregar_serie_ghi(data_path: str | Path | None = None) -> pd.DataFrame:
    """Load a clean daily series from an explicit file, a local search or the API.

    The optional ``data_path`` accepts CSV, Excel and Parquet files. The result contains
    chronological ``data`` and ``ghi`` columns.
    """
    # Prefer a file chosen by the caller.
    if data_path is not None:
        path = Path(data_path)
        df = _read_data_file(path)
        validar_proveniencia_localidades_ev(df, path)
        return limpar_serie_ghi(df)

    # Search the default data folders if no file was supplied.
    found_path = encontrar_arquivo_ghi()
    if found_path is not None:
        df = _read_data_file(found_path)
        validar_proveniencia_localidades_ev(df, found_path)
        return limpar_serie_ghi(df)

    # Query NSRDB only when no suitable local series is available.
    try:
        return limpar_serie_ghi(coletar_ghi_nrel())
    except Exception as exc:
        raise RuntimeError(
            "Nao foi encontrado arquivo local de GHI diario em data/raw/ "
            "ou data/processed/. Insira um CSV com colunas de data e GHI "
            "ou configure NREL_API_KEY e NREL_EMAIL no .env para coletar pela API."
        ) from exc


def quantizar_ghi(
    valores: pd.Series | np.ndarray | Iterable[float],
    n_niveis: int = 128,
    minimo: float | None = None,
    maximo: float | None = None,
    return_params: bool = False,
) -> pd.Series | tuple[pd.Series, dict[str, float]]:
    """Map continuous GHI to integer levels from zero through ``n_niveis - 1``.

    The default 128 levels span the fitted range. Supply training bounds via ``minimo``
    and ``maximo`` when applying a saved scale. Each omitted bound is inferred from the
    input. Values outside the range map to the nearest endpoint.

    Set ``return_params`` to return the fitted bounds and level count alongside the
    quantized series.
    """
    # Preserve the input index when converting a pandas series to floating point.
    series = pd.Series(valores, copy=True).astype(float)
    min_value = float(series.min() if minimo is None else minimo)
    max_value = float(series.max() if maximo is None else maximo)

    # A constant training series has no range, so assign level zero.
    if np.isclose(max_value, min_value):
        quantized = pd.Series(np.zeros(len(series), dtype=int), index=series.index)
    else:
        # Clip to the training range and round to the nearest discrete level.
        scaled = (series - min_value) / (max_value - min_value)
        quantized = np.rint(scaled.clip(0, 1) * (n_niveis - 1)).astype(int)
        quantized = pd.Series(quantized, index=series.index)

    # Save these parameters with the model to apply the same scale at inference.
    params = {"min": min_value, "max": max_value, "n_niveis": float(n_niveis)}
    if return_params:
        return quantized, params
    return quantized


def normalizar_minmax(
    valores: pd.Series | np.ndarray | Iterable[float],
    minimo: float | None = None,
    maximo: float | None = None,
    return_params: bool = False,
) -> pd.Series | tuple[pd.Series, dict[str, float]]:
    """Scale GHI linearly and clip the result to [0, 1].

    Supply the fitted ``minimo`` and ``maximo`` to reuse the training scale. Each
    missing bound defaults to the corresponding input extreme. With ``return_params``
    enabled, return the bounds alongside the normalized series.
    """
    # Compute (x - minimum) / (maximum - minimum) using the specified bounds.
    series = pd.Series(valores, copy=True).astype(float)
    min_value = float(series.min() if minimo is None else minimo)
    max_value = float(series.max() if maximo is None else maximo)

    # Avoid dividing by zero when all training observations coincide.
    if np.isclose(max_value, min_value):
        normalized = pd.Series(np.zeros(len(series), dtype=float), index=series.index)
    else:
        normalized = ((series - min_value) / (max_value - min_value)).clip(0, 1)

    params = {"min": min_value, "max": max_value}
    if return_params:
        return normalized, params
    return normalized


def preparar_serie_temporal(
    df: pd.DataFrame,
    lags: tuple[int, ...] | None = None,
    moving_windows: tuple[int, ...] | None = None,
    n_niveis: int = 128,
    train_ratio: float = 0.8,
    output_path: str | Path | None = PASTA_DADOS_PROCESSADOS / "ghi_features.csv",
    frequencia_modelagem: str = "diaria",
    usar_quantizacao: bool = False,
    incluir_calendario: bool = True,
) -> PreparationResult:
    """Prepare one-step-ahead GHI examples and their fitted scales.

    Use ``diaria`` for the next day or ``mensal`` for the next month. Lags and moving
    windows count periods at the selected frequency. Optional calendar features encode
    the target date cyclically.

    Fit both scales through the last training target. Continuous GHI is the default.
    Enable ``usar_quantizacao`` to train on discrete levels for the ablation study. The
    table retains quantized values for auditing in either mode.

    Return a PreparationResult with the predictor names, aligned examples, training size
    and fitted parameters. Set ``output_path`` to None to work entirely in memory.
    """
    # Validate the configuration before transforming the observations.
    if not 0 < train_ratio < 1:
        raise ValueError("train_ratio deve estar entre 0 e 1.")
    if frequencia_modelagem not in FREQUENCIAS_MODELAGEM:
        raise ValueError("frequencia_modelagem deve ser 'diaria' ou 'mensal'.")

    if lags is None:
        lags = tuple(range(1, 8)) if frequencia_modelagem == "diaria" else tuple(range(1, 13))
    if moving_windows is None:
        moving_windows = (3, 7, 30) if frequencia_modelagem == "diaria" else (3, 6, 12)

    if any(lag < 1 for lag in lags):
        raise ValueError("Todos os lags devem ser maiores ou iguais a 1.")
    if any(janela < 1 for janela in moving_windows):
        raise ValueError("Todas as janelas moveis devem ser maiores ou iguais a 1.")

    # Clean and sort the series before selecting the modeling frequency.
    serie = limpar_serie_ghi(df)
    periodo_label = "d"
    if frequencia_modelagem == "mensal":
        serie = garantir_resolucao_mensal(serie)
        periodo_label = "m"

    # A one-row shift denotes one period only on a regular grid. Reject gaps before constructing
    # any lagged predictors.
    frequencia_esperada = "D" if frequencia_modelagem == "diaria" else "ME"
    grade_esperada = pd.date_range(
        serie["data"].min(),
        serie["data"].max(),
        freq=frequencia_esperada,
    )
    if len(grade_esperada) != len(serie) or not np.array_equal(
        grade_esperada.to_numpy(), serie["data"].to_numpy()
    ):
        raise ValueError(
            f"A serie {frequencia_modelagem} possui periodos ausentes; "
            "preencha ou remova o intervalo incompleto antes de criar lags."
        )

    # A window of N periods requires N-1 earlier rows. A lag of k uses shift(k-1) because lag
    # names are relative to the next target.
    historico_necessario = max(
        [lag - 1 for lag in lags] + [janela - 1 for janela in moving_windows],
        default=0,
    )
    # The final origin has no observed target for t+1.
    quantidade_modelagem = len(serie) - historico_necessario - 1
    train_size = int(quantidade_modelagem * train_ratio)
    if train_size <= 0 or train_size >= quantidade_modelagem:
        raise ValueError(
            "A serie nao tem observacoes suficientes para criar treino e teste "
            "apos lags e medias moveis."
        )

    # Map the training count back to the raw series, including the initial history and the final
    # training target.
    raw_train_size = historico_necessario + train_size + 1

    # Fit both scales without consulting test observations. The upper index in loc is inclusive.
    train_ghi = serie.loc[: raw_train_size - 1, "ghi"]
    ghi_quantizado, quantization_params = quantizar_ghi(
        serie["ghi"],
        n_niveis=n_niveis,
        minimo=float(train_ghi.min()),
        maximo=float(train_ghi.max()),
        return_params=True,
    )
    if usar_quantizacao:
        # Reproduce the quantization ablation used in earlier experiments.
        ghi_normalizado, normalization_params = normalizar_minmax(
            ghi_quantizado,
            minimo=0,
            maximo=n_niveis - 1,
            return_params=True,
        )
        target_transform = "quantizado_128_minmax"
    else:
        # Preserve continuous GHI within the fitted range and clip future extremes to the
        # training bounds.
        ghi_normalizado, normalization_params = normalizar_minmax(
            serie["ghi"],
            minimo=float(train_ghi.min()),
            maximo=float(train_ghi.max()),
            return_params=True,
        )
        target_transform = "continuo_minmax"

    # Keep both representations alongside the original observations.
    dados = serie.copy()
    dados["ghi_quantizado"] = ghi_quantizado.astype(int)
    dados["ghi_normalizado"] = ghi_normalizado.astype(float)

    # Align lagged values and rolling means with the next-period target.
    dados_modelagem, feature_columns = criar_features_temporais(
        dados,
        lags=lags,
        moving_windows=moving_windows,
        periodo_label=periodo_label,
        incluir_calendario=incluir_calendario,
    )
    # Determine the split from the number of complete examples.
    train_size = int(len(dados_modelagem) * train_ratio)

    # In-memory use and tests can skip file output.
    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        dados_modelagem.to_csv(output_path, index=False)

    return PreparationResult(
        dados_modelagem=dados_modelagem,
        feature_columns=feature_columns,
        train_size=train_size,
        quantization_params=quantization_params,
        normalization_params=normalization_params,
        target_transform=target_transform,
    )


coletar_ghi = coletar_ghi_nrel
consultar_anos_disponiveis = consultar_anos_disponiveis_nsrdb
limpar_ghi = limpar_serie_ghi
agregar_por_dia = garantir_resolucao_diaria
agregar_por_mes = garantir_resolucao_mensal


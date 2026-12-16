"""Collect and validate observations, then train a separate model set for each site.

Repeat the same pipeline independently at every registered factory. These
CSVs form the study's auditable dataset, so the batch runner checks their
coverage and provenance in addition to the single-series checks.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import math
import multiprocessing as mp
import os
from pathlib import Path
import traceback
import warnings

import numpy as np
import pandas as pd

from solar_forecasting.utils.config import PASTA_DADOS_BRUTOS, PASTA_DADOS_PROCESSADOS, PASTA_MODELOS, PASTA_RESULTADOS
from solar_forecasting.data_preparation.sites import LOCALIDADES_EV, distancia_haversine_km
from solar_forecasting.utils.helpers import criar_pastas

# Agg renders PNGs without opening a graphical window.
os.environ.setdefault("MPLBACKEND", "Agg")
# Use a project cache when the system configuration directory is read-only.
os.environ.setdefault(
    "MPLCONFIGDIR",
    str((Path(__file__).resolve().parents[2] / ".matplotlib-cache").resolve()),
)

# Reduce console noise during batch processing.
warnings.filterwarnings('ignore')


# Use the central site registry as the single source of location metadata.
LOCALIDADES = LOCALIDADES_EV

OUTPUT_DIR = PASTA_DADOS_BRUTOS / "ev_sites"
MANIFESTO_DADOS = OUTPUT_DIR / "nsrdb_manifest.csv"
RESULTADOS_DIR = PASTA_RESULTADOS / "all_sites"
# Keep corrected monthly scores separate from the older protocol.
# This prevents accidental mixing of tables when preparing the paper.
RESULTADOS_MENSAIS_DIR = PASTA_RESULTADOS / "corrected_monthly_evaluation"
ANO_INICIAL_DADOS = 2019
ANO_FINAL_DADOS = 2024
COLUNAS_ESTATISTICAS_HORARIAS = [
    "ghi_horario_media",
    "ghi_horario_sigma",
    "ghi_horario_cov",
    "ghi_horario_cov_percentual",
    "ghi_horario_observacoes",
    "ghi_horario_intervalo_mediano_horas",
    "ghi_horario_fonte_estatistica",
]


def nome_arquivo(local: str) -> str:
    """Convert a site display name into a path component."""
    return local.lower().replace(" ", "_").replace("-", "_")


def calcular_sha256(arquivo: Path) -> str:
    """Compute SHA-256 incrementally so large files do not need to fit in memory."""
    digest = hashlib.sha256()
    with arquivo.open("rb") as stream:
        # Read one MiB per iteration.
        for bloco in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(bloco)
    return digest.hexdigest()


def ler_estatisticas_horarias_localidade(local: dict) -> dict[str, float | str]:
    """Read hourly dispersion statistics recorded at collection time when available."""
    arquivo = OUTPUT_DIR / f"{nome_arquivo(local['nome'])}.csv"
    base = {
        "Localidade": local["nome"],
        "Pais": local["pais"],
        "ghi_horario_media": float("nan"),
        "ghi_horario_sigma": float("nan"),
        "ghi_horario_cov": float("nan"),
        "ghi_horario_cov_percentual": float("nan"),
        "ghi_horario_observacoes": float("nan"),
        "ghi_horario_intervalo_mediano_horas": float("nan"),
        "ghi_horario_fonte_estatistica": "indisponivel_csv_diario",
    }
    if not arquivo.exists():
        return base

    dados = pd.read_csv(arquivo, nrows=1)
    for coluna in COLUNAS_ESTATISTICAS_HORARIAS:
        if coluna in dados.columns:
            base[coluna] = dados.iloc[0][coluna]
    return base


def gerar_manifesto_dados() -> pd.DataFrame:
    """Record metadata and checksums for fully validated site CSVs.

    Validate each file before hashing it. Subsequent checks can then detect
    any changes to its contents after collection.
    """
    registros = []
    for local in LOCALIDADES:
        # Use the same filename convention as the site data collector.
        arquivo = OUTPUT_DIR / f"{nome_arquivo(local['nome'])}.csv"
        valido, motivo = validar_csv_nrel_localidade(arquivo, local)
        if not valido:
            raise RuntimeError(
                f"Nao foi possivel gerar manifesto para {local['nome']}: {motivo}"
            )

        # Metadata is constant throughout a validated file. Read it once.
        dados = pd.read_csv(arquivo)
        primeira = dados.iloc[0]
        registros.append(
            {
                "arquivo": arquivo.name,
                "localidade": local["nome"],
                "sha256": calcular_sha256(arquivo),
                "registros": len(dados),
                "inicio": dados["data"].min(),
                "fim": dados["data"].max(),
                "lat": primeira["lat"],
                "lon": primeira["lon"],
                "lat_grade_nsrdb": primeira["lat_grade_nsrdb"],
                "lon_grade_nsrdb": primeira["lon_grade_nsrdb"],
                "site_id_nsrdb": primeira["site_id_nsrdb"],
                "fonte_dados": primeira["fonte_dados"],
                "produto_dados": primeira["produto_dados"],
                "versao_dados": primeira["versao_dados"],
                "data_coleta_utc": primeira["data_coleta_utc"],
            }
        )

    # Fix line endings so the same data has a stable hash across platforms.
    manifesto = pd.DataFrame(registros)
    manifesto.to_csv(MANIFESTO_DADOS, index=False, lineterminator="\n")
    return manifesto


def validar_csv_nrel_localidade(arquivo: Path, local: dict) -> tuple[bool, str]:
    """Validate the contents, date coverage and provenance of an NSRDB CSV.

    Return (valido, motivo) with the first failure and a message suitable for
    the terminal. Stopping immediately avoids checking absent columns when
    the schema is incomplete.
    """
    # Import here to avoid a circular dependency at module load time.
    from solar_forecasting.data_preparation.preprocessing import NSRDB_API_URL, NSRDB_DAILY_AGGREGATION, NSRDB_GHI_UNIT, NSRDB_PRODUCT, NSRDB_SOURCE

    # Check that the file exists and can be parsed.
    if not arquivo.exists():
        return False, "arquivo nao existe"

    try:
        dados = pd.read_csv(arquivo)
    except Exception as exc:
        return False, f"nao foi possivel ler o CSV: {exc}"

    # Require the columns needed to reproduce and audit data collection.
    colunas_obrigatorias = {
        "data",
        "ghi",
        "localidade",
        "pais",
        "lat",
        "lon",
        "endereco_localidade",
        "fonte_localidade",
        "fonte_coordenadas",
        "metodo_coordenadas",
        "osm_elemento",
        "ano",
        "fonte_dados",
        "produto_dados",
        "versao_dados",
        "endpoint_api",
        "intervalo_minutos",
        "agregacao",
        "unidade_ghi",
        "lat_grade_nsrdb",
        "lon_grade_nsrdb",
        "site_id_nsrdb",
        "source_nsrdb",
        "timezone_nsrdb",
        "elevacao_grade_m",
        "ghi_unidade_api",
        "data_coleta_utc",
    }
    faltantes = sorted(colunas_obrigatorias - set(dados.columns))
    if faltantes:
        return False, f"colunas de proveniencia ausentes: {', '.join(faltantes)}"

    # Reject older synthetic files labeled lat_*_lon_* before matching the
    # site to the registry.
    localidades = dados["localidade"].dropna().astype(str).unique().tolist()
    if any(valor.startswith("lat_") and "_lon_" in valor for valor in localidades):
        return False, "campo localidade indica geracao sintetica por latitude/longitude"

    if set(localidades) != {local["nome"]}:
        return False, f"localidade no CSV nao corresponde a {local['nome']}"

    # Site and country must match the registry in every row.
    paises = dados["pais"].dropna().astype(str).unique().tolist()
    if set(paises) != {local["pais"]}:
        return False, f"pais no CSV nao corresponde a {local['pais']}"

    # Check the product, sampling interval and units. A change to any of
    # these requires explicit review before accepting the observations.
    metadados_esperados = {
        "fonte_dados": NSRDB_SOURCE,
        "produto_dados": NSRDB_PRODUCT,
        "endpoint_api": NSRDB_API_URL,
        "intervalo_minutos": 60,
        "agregacao": NSRDB_DAILY_AGGREGATION,
        "unidade_ghi": NSRDB_GHI_UNIT,
    }
    for coluna, esperado in metadados_esperados.items():
        # A singleton set checks both the value and its consistency across rows.
        encontrados = set(dados[coluna].dropna().unique().tolist())
        if encontrados != {esperado}:
            return False, f"{coluna} deve ser {esperado}"

    if dados["versao_dados"].isna().any():
        return False, "versao_dados nao pode ser vazia"

    # Check data quality and daily coverage.
    datas = pd.to_datetime(dados["data"], errors="coerce")
    if datas.isna().any():
        return False, "ha datas invalidas"
    if datas.duplicated().any():
        return False, "ha datas duplicadas"

    # Build the full calendar, including February 29 in leap years.
    datas_esperadas = pd.date_range(
        f"{ANO_INICIAL_DADOS}-01-01",
        f"{ANO_FINAL_DADOS}-12-31",
        freq="D",
    )
    if len(datas) != len(datas_esperadas) or not datas.sort_values().reset_index(
        drop=True
    ).equals(pd.Series(datas_esperadas)):
        return False, (
            f"cobertura diaria deve ser completa de {ANO_INICIAL_DADOS}-01-01 "
            f"a {ANO_FINAL_DADOS}-12-31"
        )

    # Cross-check the year column against each date.
    anos = pd.to_numeric(dados["ano"], errors="coerce")
    if anos.isna().any() or not (
        anos.astype(int).to_numpy() == datas.dt.year.to_numpy()
    ).all():
        return False, "coluna ano nao corresponde as datas"

    # Check that daily mean irradiance lies in a physically plausible range in W/m2.
    ghi = pd.to_numeric(dados["ghi"], errors="coerce")
    if ghi.isna().any() or not ghi.between(0, 500).all():
        return False, "GHI diario deve estar entre 0 e 500 W/m2"

    # Match the factory coordinates to the site registry.
    latitudes = pd.to_numeric(dados["lat"], errors="coerce")
    longitudes = pd.to_numeric(dados["lon"], errors="coerce")
    if latitudes.isna().any() or not all(
        math.isclose(value, local["lat"], abs_tol=1e-6) for value in latitudes.unique()
    ):
        return False, "latitude no CSV nao corresponde a localidade"
    if longitudes.isna().any() or not all(
        math.isclose(value, local["lon"], abs_tol=1e-6) for value in longitudes.unique()
    ):
        return False, "longitude no CSV nao corresponde a localidade"

    # Verify the geographic and institutional sources used in the audit.
    metadados_localidade = {
        "endereco_localidade": local["endereco"],
        "fonte_localidade": local["fonte_localidade"],
        "fonte_coordenadas": local["fonte_coordenadas"],
        "metodo_coordenadas": local["metodo_coordenadas"],
        "osm_elemento": local["osm_elemento"],
    }
    for coluna, esperado in metadados_localidade.items():
        encontrados = set(dados[coluna].dropna().astype(str).unique().tolist())
        if encontrados != {esperado}:
            return False, f"{coluna} nao corresponde ao cadastro auditavel"

    # Check the NSRDB grid point actually used for this site.
    lat_grade = pd.to_numeric(dados["lat_grade_nsrdb"], errors="coerce")
    lon_grade = pd.to_numeric(dados["lon_grade_nsrdb"], errors="coerce")
    if lat_grade.isna().any() or lon_grade.isna().any():
        return False, "coordenadas da grade NSRDB ausentes"
    if len(lat_grade.unique()) != 1 or len(lon_grade.unique()) != 1:
        return False, "o ponto da grade NSRDB mudou dentro do mesmo CSV"

    # A grid point can differ from the factory coordinates. The study
    # requires the distance between them to remain within 5 km.
    distancia_grade = distancia_haversine_km(
        local["lat"],
        local["lon"],
        float(lat_grade.iloc[0]),
        float(lon_grade.iloc[0]),
    )
    if distancia_grade > 5:
        return False, f"ponto NSRDB esta distante demais da fabrica: {distancia_grade:.2f} km"

    # Check the remaining metadata supplied directly by the API.
    if dados["site_id_nsrdb"].isna().any() or dados["source_nsrdb"].isna().any():
        return False, "identificacao do ponto NSRDB ausente"
    unidades_api = set(
        dados["ghi_unidade_api"].dropna().astype(str).str.lower().unique().tolist()
    )
    if unidades_api != {"w/m2"}:
        return False, "unidade GHI retornada pela API deve ser w/m2"
    if dados["data_coleta_utc"].isna().any():
        return False, "data de coleta da API ausente"

    # All required checks have passed.
    return True, "CSV validado como NLR/NSRDB"


def coletar_localidade_nrel(local: dict, arquivo: Path) -> pd.DataFrame:
    """Collect a site's observations and validate the saved CSV before returning."""
    from solar_forecasting.data_preparation.preprocessing import coletar_ghi_nrel

    print(f"  Coletando dados de {local['nome']} da API NLR/NSRDB...")
    # Pass the complete site metadata through to the saved file.
    df = coletar_ghi_nrel(
        lat=local["lat"],
        lon=local["lon"],
        city=local["nome"],
        pais=local["pais"],
        endereco=local["endereco"],
        fonte_localidade=local["fonte_localidade"],
        fonte_coordenadas=local["fonte_coordenadas"],
        metodo_coordenadas=local["metodo_coordenadas"],
        osm_elemento=local["osm_elemento"],
        start_year=ANO_INICIAL_DADOS,
        end_year=ANO_FINAL_DADOS,
        inter=60,
        output_path=arquivo,
    )

    # Validate the on-disk result after writing.
    valido, motivo = validar_csv_nrel_localidade(arquivo, local)
    if not valido:
        raise RuntimeError(f"Arquivo coletado nao passou na validacao de origem: {motivo}")

    print(f"  Dados NLR/NSRDB salvos e validados em: {arquivo}")
    return df


def carregar_ou_coletar_localidade(local: dict, forcar_download: bool = False) -> pd.DataFrame:
    """Reuse a validated local CSV or collect the site again."""
    from solar_forecasting.data_preparation.preprocessing import carregar_serie_ghi

    nome = local["nome"]
    arquivo = OUTPUT_DIR / f"{nome_arquivo(nome)}.csv"

    # Check every requirement before reusing a local file.
    if arquivo.exists() and not forcar_download:
        valido, motivo = validar_csv_nrel_localidade(arquivo, local)
        if not valido:
            print(f"  CSV local invalido para {nome}: {motivo}")
            print("  Recoletando pela API NLR/NSRDB para evitar uso de dados sinteticos.")
            # Never fall back silently to an invalid file.
            return coletar_localidade_nrel(local, arquivo)

        print(f"  Carregando CSV NLR/NSRDB validado de {nome}...")
        return carregar_serie_ghi(arquivo)

    if forcar_download and arquivo.exists():
        print(f"  Download forcado para {nome}; o CSV local sera substituido apos coleta valida.")

    # Only the official API can replace a missing or invalid site CSV.
    try:
        return coletar_localidade_nrel(local, arquivo)
    except Exception as exc:
        raise RuntimeError(
            "Falha ao coletar dados reais da API NLR/NSRDB. "
            "O pipeline foi interrompido porque dados sinteticos nao sao mais aceitos."
        ) from exc


def caminho_resultados_frequencia(frequencia_modelagem: str) -> Path:
    """Resolve the output directory for the requested time resolution."""
    if frequencia_modelagem == "diaria":
        return RESULTADOS_DIR
    if frequencia_modelagem == "mensal":
        return RESULTADOS_MENSAIS_DIR
    raise ValueError("frequencia_modelagem deve ser 'diaria' ou 'mensal'.")


def treinar_localidade(
    local: dict,
    verbose: bool = True,
    forcar_download: bool = False,
    frequencia_modelagem: str = "diaria",
    repeticoes_redes: int = 3,
    seed_base: int = 42,
    gerar_figuras: bool = True,
    reter_modelos: bool = True,
) -> dict:
    """Train and evaluate one site's models independently.

    Pass a site from LOCALIDADES_EV. Use verbose to show progress and
    forcar_download to bypass the local CSV. Set frequencia_modelagem to
    diaria for the next day or mensal for the next month.

    For MLP, RNN and LSTM, repeticoes_redes controls the number of seeds
    starting at seed_base. Average their predictions for the ensemble.
    Disabling gerar_figuras still produces the CSV tables.

    Return site metadata, metrics and optionally the fitted models. Batch
    runs disable reter_modelos because the models have already been saved
    and keeping the TensorFlow objects would accumulate memory across sites.
    """
    # Delay training imports so validation and collection stay lightweight.
    if repeticoes_redes < 1:
        raise ValueError("repeticoes_redes deve ser positivo.")

    from solar_forecasting.reporting.metrics import calcular_metricas, salvar_previsoes
    from solar_forecasting.reporting.metrics import desnormalizar_ghi
    from solar_forecasting.models.baselines.baselines import normalizar_previsoes_fisicas, prever_baselines
    from solar_forecasting.data_preparation.features import dividir_treino_teste_temporal
    from solar_forecasting.reporting.plots import salvar_graficos
    from solar_forecasting.models import (
        salvar_modelo,
        treinar_lstm,
        treinar_mlp,
        treinar_rnn,
        treinar_vizinhos_historicos,
        treinar_xgboost,
    )
    from solar_forecasting.data_preparation.preprocessing import preparar_serie_temporal

    nome = local["nome"]
    pais = local["pais"]
    resultados_dir = caminho_resultados_frequencia(frequencia_modelagem)
    resultados_dir.mkdir(parents=True, exist_ok=True)
    
    if verbose:
        print(f"\n{'='*60}")
        print(f"Localidade: {nome} ({pais})")
        print(f"Frequencia: {frequencia_modelagem}")
        print(f"Latitude: {local['lat']}, Longitude: {local['lon']}")
        print(f"{'='*60}")
    
    # Load only validated observations from the official source.
    serie_ghi = carregar_ou_coletar_localidade(local, forcar_download=forcar_download)
    
    # Build and save this site's feature table.
    if verbose:
        print("  Preparando serie temporal continua, lags e calendario...")
    sufixo_features = "" if frequencia_modelagem == "diaria" else "_mensal_v2"
    preparation = preparar_serie_temporal(
        serie_ghi,
        output_path=(
            PASTA_DADOS_PROCESSADOS
            / "ev_sites"
            / f"{nome_arquivo(nome)}_features{sufixo_features}.csv"
        ),
        frequencia_modelagem=frequencia_modelagem,
    )
    dados = preparation.dados_modelagem
    feature_columns = preparation.feature_columns
    
    # Reserve the last 20% of rows for a chronological holdout.
    X_train, X_test, y_train, y_test, dados_treino, dados_teste = dividir_treino_teste_temporal(
        dados,
        feature_columns,
        target_column="ghi_alvo",
        train_ratio=0.8,
    )
    # Report each forecast against its target date at t + 1.
    datas_teste = pd.to_datetime(dados_teste["data_alvo"])
    
    # Use site-specific model names so successive sites cannot overwrite each other.
    pasta_modelo_local = PASTA_MODELOS / (
        "sites"
        if frequencia_modelagem == "diaria"
        else "corrected_monthly_evaluation"
    )
    pasta_modelo_local.mkdir(parents=True, exist_ok=True)

    treinadores = {
        "XGBoost": (treinar_xgboost, "xgboost", ".joblib", False),
        "MLP": (treinar_mlp, "mlp", ".joblib", True),
        "RNN": (treinar_rnn, "rnn", ".keras", True),
        "LSTM": (treinar_lstm, "lstm", ".keras", True),
        "VizinhosHistoricos": (
            treinar_vizinhos_historicos,
            "vizinhos_historicos",
            ".joblib",
            False,
        ),
    }
    modelos = {}
    predicoes = {}
    predicoes_repeticoes = []
    for nome_modelo, (treinador, slug, extensao, repetir) in treinadores.items():
        if verbose:
            print(f"  Treinando {nome_modelo}...")
        sementes = list(range(seed_base, seed_base + repeticoes_redes)) if repetir else [seed_base]
        previsoes_semente = []
        modelos_semente = []
        for semente in sementes:
            modelo = treinador(X_train, y_train, random_state=semente)
            if reter_modelos:
                modelos_semente.append(modelo)
            y_pred_semente = (
                pd.Series(modelo.predict(X_test), index=y_test.index)
                .clip(0, 1)
                .reset_index(drop=True)
            )
            previsoes_semente.append(y_pred_semente)
            sufixo_seed = f"_seed{semente}" if repetir else ""
            salvar_modelo(
                modelo,
                pasta_modelo_local
                / f"{slug}_{nome_arquivo(nome)}{sufixo_seed}{extensao}",
            )
            predicoes_repeticoes.append(
                {
                    "Localidade": nome,
                    "Pais": pais,
                    "Modelo": nome_modelo,
                    "Seed": semente,
                    "Predicao_normalizada": y_pred_semente,
                }
            )
        if reter_modelos:
            modelos[nome_modelo] = modelos_semente if repetir else modelos_semente[0]
        predicoes[nome_modelo] = pd.concat(previsoes_semente, axis=1).mean(axis=1)

    # Evaluate seasonal baselines as part of the same forecast protocol.
    baselines_original = prever_baselines(
        dados_treino,
        dados_teste,
        frequencia=frequencia_modelagem,
    )
    baselines_normalizados = normalizar_previsoes_fisicas(
        baselines_original,
        preparation.quantization_params,
    )
    predicoes.update(baselines_normalizados)

    # Reset row indices to align dates, observations and forecast arrays.
    y_test_reset = y_test.reset_index(drop=True)
    datas_reset = datas_teste.reset_index(drop=True)
    y_test_original = dados_teste["ghi_alvo_original"].reset_index(drop=True)
    predicoes_original = {
        nome_modelo: desnormalizar_ghi(y_pred, preparation.quantization_params)
        for nome_modelo, y_pred in predicoes.items()
        if nome_modelo not in baselines_original
    }
    predicoes_original.update(
        {
            nome_modelo: pd.Series(valores).reset_index(drop=True)
            for nome_modelo, valores in baselines_original.items()
        }
    )

    # Keep seed dispersion separate from the ensemble score used to
    # compare models.
    metricas_repeticoes = []
    for registro in predicoes_repeticoes:
        predicao_wm2 = desnormalizar_ghi(
            registro.pop("Predicao_normalizada"),
            preparation.quantization_params,
        )
        metrica_seed = calcular_metricas(
            y_test_original,
            predicao_wm2,
            registro["Modelo"],
            sufixo="wm2",
        )
        metricas_repeticoes.append({**registro, **metrica_seed})

    # Report metrics on the normalized scale and in W/m2.
    metricas_modelos = {}
    for nome_modelo in predicoes:
        metricas = calcular_metricas(
            y_test_reset,
            predicoes[nome_modelo],
            nome_modelo,
            sufixo="normalizado",
        )
        metricas.update(
            calcular_metricas(
                y_test_original,
                predicoes_original[nome_modelo],
                nome_modelo,
                sufixo="wm2",
            )
        )
        # Retain geographic metadata for the cross-site table.
        metricas["Localidade"] = nome
        metricas["Pais"] = pais
        metricas["Lat"] = local["lat"]
        metricas["Lon"] = local["lon"]
        metricas_modelos[nome_modelo] = metricas
    
    # Save individual observations and predictions for auditing and plotting.
    pasta_previsoes_local = resultados_dir / "forecasts"
    pasta_previsoes_local.mkdir(parents=True, exist_ok=True)
    salvar_previsoes(
        datas_reset,
        y_test_reset,
        predicoes,
        pasta_previsoes_local / nome_arquivo(nome),
        y_true_original=y_test_original,
        predicoes_original=predicoes_original,
    )
    
    # Plot the same site's results on both scales.
    if gerar_figuras:
        pasta_figuras_local = resultados_dir / "figures"
        pasta_figuras_local.mkdir(parents=True, exist_ok=True)
        salvar_graficos(
            datas_reset,
            y_test_reset,
            predicoes,
            pasta_figuras_local / nome_arquivo(nome) / "normalized",
        )
        salvar_graficos(
            datas_reset,
            y_test_original,
            predicoes_original,
            pasta_figuras_local / nome_arquivo(nome) / "wm2",
            y_label=f"GHI medio {frequencia_modelagem} (W/m2)",
            titulo_sufixo=" - escala real",
        )
    
    if verbose:
        for nome_modelo, metricas in metricas_modelos.items():
            print(f"\n  Metricas {nome_modelo}:")
            print(f"    MAE normalizado: {metricas['MAE_normalizado']:.4f}")
            print(f"    RMSE normalizado: {metricas['RMSE_normalizado']:.4f}")
            print(f"    MAE W/m2: {metricas['MAE_wm2']:.2f}")
            print(f"    RMSE W/m2: {metricas['RMSE_wm2']:.2f}")
            print(f"    nRMSE W/m2: {metricas['nRMSE_percentual_wm2']:.2f}%")
            print(f"    R2 W/m2: {metricas['R2_wm2']:.4f}")

    # Save per-site tables so an interrupted batch can resume without
    # retraining completed models.
    pasta_parciais = resultados_dir / "partial_site_results"
    pasta_parciais.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(metricas_modelos.values()).to_csv(
        pasta_parciais / f"metricas_{nome_arquivo(nome)}.csv",
        index=False,
    )
    pd.DataFrame(metricas_repeticoes).to_csv(
        pasta_parciais / f"seeds_{nome_arquivo(nome)}.csv",
        index=False,
    )
    
    # Pass the site results to the batch summary in main.
    return {
        "localidade": nome,
        "pais": pais,
        "lat": local["lat"],
        "lon": local["lon"],
        "frequencia_modelagem": frequencia_modelagem,
        "xgboost": metricas_modelos["XGBoost"],
        "mlp": metricas_modelos["MLP"],
        "rnn": metricas_modelos["RNN"],
        "lstm": metricas_modelos["LSTM"],
        "metricas_modelos": metricas_modelos,
        "metricas_repeticoes": metricas_repeticoes,
        "modelos": modelos,
        "dados": dados,
        "y_test": y_test_reset,
        "predicoes": predicoes,
        "y_test_original": y_test_original,
        "predicoes_original": predicoes_original,
        "datas_teste": datas_reset,
        "feature_columns": feature_columns,
        "target_transform": preparation.target_transform,
        "inicio_treino": pd.to_datetime(dados_treino["data_alvo"]).min(),
        "fim_treino": pd.to_datetime(dados_treino["data_alvo"]).max(),
        "inicio_teste": pd.to_datetime(dados_teste["data_alvo"]).min(),
        "fim_teste": pd.to_datetime(dados_teste["data_alvo"]).max(),
        "n_treino": len(dados_treino),
        "n_teste": len(dados_teste),
        "estatisticas_horarias": ler_estatisticas_horarias_localidade(local),
    }


def reconstruir_resultado_localidade(
    local: dict,
    frequencia_modelagem: str = "mensal",
) -> dict:
    """Rebuild metrics from saved forecasts after checking row alignment."""
    from solar_forecasting.reporting.metrics import calcular_metricas
    from solar_forecasting.data_preparation.features import dividir_treino_teste_temporal
    from solar_forecasting.data_preparation.preprocessing import preparar_serie_temporal

    resultados_dir = caminho_resultados_frequencia(frequencia_modelagem)
    slug_local = nome_arquivo(local["nome"])
    arquivo_previsoes = (
        resultados_dir / "forecasts" / slug_local / "previsoes_modelos.csv"
    )
    if not arquivo_previsoes.exists():
        raise FileNotFoundError(f"Previsoes ausentes para {local['nome']}.")
    previsoes = pd.read_csv(arquivo_previsoes, parse_dates=["data"])

    # Repeat only preprocessing to verify the dates, observations, features
    # and split against the current implementation.
    serie = carregar_ou_coletar_localidade(local, forcar_download=False)
    preparation = preparar_serie_temporal(
        serie,
        output_path=None,
        frequencia_modelagem=frequencia_modelagem,
    )
    dados = preparation.dados_modelagem
    _, _, _, _, dados_treino, dados_teste = dividir_treino_teste_temporal(
        dados,
        preparation.feature_columns,
        target_column="ghi_alvo",
        train_ratio=0.8,
    )
    datas_esperadas = pd.to_datetime(dados_teste["data_alvo"]).reset_index(drop=True)
    y_normalizado = dados_teste["ghi_alvo"].reset_index(drop=True)
    y_wm2 = dados_teste["ghi_alvo_original"].reset_index(drop=True)
    if not previsoes["data"].reset_index(drop=True).equals(datas_esperadas):
        raise ValueError(f"Datas salvas divergentes para {local['nome']}.")
    if not np.allclose(previsoes["ghi_real_wm2"], y_wm2, rtol=0, atol=1e-9):
        raise ValueError(f"Valores de referencia divergentes para {local['nome']}.")

    modelos = {
        "XGBoost": "xgboost",
        "MLP": "mlp",
        "RNN": "rnn",
        "LSTM": "lstm",
        "VizinhosHistoricos": "vizinhoshistoricos",
        "Persistencia": "persistencia",
        "SazonalIngenuo": "sazonalingenuo",
        "Climatologia": "climatologia",
    }
    metricas_modelos = {}
    for nome_modelo, slug_modelo in modelos.items():
        coluna_norm = f"ghi_previsto_{slug_modelo}_normalizado"
        coluna_wm2 = f"ghi_previsto_{slug_modelo}_wm2"
        if coluna_norm not in previsoes or coluna_wm2 not in previsoes:
            raise ValueError(f"Previsao de {nome_modelo} ausente para {local['nome']}.")
        metricas = calcular_metricas(
            y_normalizado,
            previsoes[coluna_norm],
            nome_modelo,
            sufixo="normalizado",
        )
        metricas.update(
            calcular_metricas(
                y_wm2,
                previsoes[coluna_wm2],
                nome_modelo,
                sufixo="wm2",
            )
        )
        metricas.update(
            {
                "Localidade": local["nome"],
                "Pais": local["pais"],
                "Lat": local["lat"],
                "Lon": local["lon"],
            }
        )
        metricas_modelos[nome_modelo] = metricas

    arquivo_seeds = resultados_dir / "partial_site_results" / f"seeds_{slug_local}.csv"
    metricas_repeticoes = (
        pd.read_csv(arquivo_seeds).to_dict("records")
        if arquivo_seeds.exists() and arquivo_seeds.stat().st_size > 1
        else []
    )
    return {
        "localidade": local["nome"],
        "pais": local["pais"],
        "lat": local["lat"],
        "lon": local["lon"],
        "frequencia_modelagem": frequencia_modelagem,
        "metricas_modelos": metricas_modelos,
        "metricas_repeticoes": metricas_repeticoes,
        "feature_columns": preparation.feature_columns,
        "target_transform": preparation.target_transform,
        "inicio_treino": pd.to_datetime(dados_treino["data_alvo"]).min(),
        "fim_treino": pd.to_datetime(dados_treino["data_alvo"]).max(),
        "inicio_teste": pd.to_datetime(dados_teste["data_alvo"]).min(),
        "fim_teste": pd.to_datetime(dados_teste["data_alvo"]).max(),
        "n_treino": len(dados_treino),
        "n_teste": len(dados_teste),
        "estatisticas_horarias": ler_estatisticas_horarias_localidade(local),
    }


def consolidar_resultados(resultados: list[dict], resultados_dir: Path) -> pd.DataFrame:
    """Save the combined tables for one forecast resolution."""
    from solar_forecasting.reporting.metrics import comparar_mae_com_referencia, resumir_metricas_por_modelo

    # Produce one row per site and model.
    print("\n" + "="*60)
    print("TABELA COMPARATIVA FINAL")
    print("="*60)

    metricas_geral = []
    for res in resultados:
        if "erro" not in res:
            for nome_modelo, metricas in res["metricas_modelos"].items():
                metricas_geral.append({
                    "Localidade": res["localidade"],
                    "Pais": res["pais"],
                    "Frequencia": res["frequencia_modelagem"],
                    "Modelo": nome_modelo,
                    **{
                        chave: valor
                        for chave, valor in metricas.items()
                        if chave != "Modelo"
                        and chave not in {"Localidade", "Pais", "Lat", "Lon"}
                    },
                })

    df_metricas = pd.DataFrame(metricas_geral)
    df_metricas = df_metricas.sort_values(["Localidade", "MAE_wm2", "Modelo"])
    df_metricas.to_csv(resultados_dir / "metricas_geral.csv", index=False)

    # Treat sites as the units of replication when summarizing scores.
    df_resumo_modelos = resumir_metricas_por_modelo(df_metricas, "MAE_wm2")
    df_resumo_modelos.to_csv(
        resultados_dir / "resumo_modelos_mae.csv",
        index=False,
    )
    if "Climatologia" in set(df_metricas["Modelo"]):
        df_comparacao = comparar_mae_com_referencia(df_metricas, "Climatologia")
        df_comparacao.to_csv(
            resultados_dir / "comparacao_climatologia.csv",
            index=False,
        )

    # Keep individual seed scores separate so initialization sensitivity
    # does not inflate the number of independent sites.
    metricas_repeticoes = [
        linha
        for res in resultados
        if "erro" not in res
        for linha in res.get("metricas_repeticoes", [])
    ]
    df_repeticoes = pd.DataFrame(metricas_repeticoes)
    if not df_repeticoes.empty:
        df_repeticoes.to_csv(
            resultados_dir / "metricas_por_seed.csv",
            index=False,
        )
        resumo_seeds = (
            df_repeticoes.groupby(["Localidade", "Pais", "Modelo"], as_index=False)
            .agg(
                N_seeds=("Seed", "nunique"),
                MAE_wm2_media_seeds=("MAE_wm2", "mean"),
                MAE_wm2_desvio_seeds=("MAE_wm2", "std"),
                RMSE_wm2_media_seeds=("RMSE_wm2", "mean"),
                RMSE_wm2_desvio_seeds=("RMSE_wm2", "std"),
            )
        )
        resumo_seeds.to_csv(
            resultados_dir / "variabilidade_sementes.csv",
            index=False,
        )

    divisoes = pd.DataFrame(
        [
            {
                "Localidade": res["localidade"],
                "Frequencia": res["frequencia_modelagem"],
                "Inicio_treino": res["inicio_treino"],
                "Fim_treino": res["fim_treino"],
                "N_treino": res["n_treino"],
                "Inicio_teste": res["inicio_teste"],
                "Fim_teste": res["fim_teste"],
                "N_teste": res["n_teste"],
                "Horizonte_passos": 1,
                "Modo": "walk_forward_modelo_fixo_com_observacao_t",
                "Transformacao_alvo": res["target_transform"],
                "Features": ";".join(res["feature_columns"]),
                "Status_inferencia": "retrospectiva_exploratoria",
            }
            for res in resultados
            if "erro" not in res
        ]
    )
    divisoes.to_csv(resultados_dir / "protocolo_temporal.csv", index=False)

    print("\nTabela de metricas (todas as localidades):")
    print(df_metricas.to_string(index=False))

    # Put competing models on a single row for direct comparison.
    resumo = []
    estatisticas_horarias = []
    for res in resultados:
        if "erro" not in res:
            linha_resumo = {
                "Localidade": res["localidade"],
                "Pais": res["pais"],
                "Frequencia": res["frequencia_modelagem"],
                "Lat": res["lat"],
                "Lon": res["lon"],
            }
            for nome_modelo, metricas in res["metricas_modelos"].items():
                linha_resumo.update({
                    f"{nome_modelo}_MAE_normalizado": metricas["MAE_normalizado"],
                    f"{nome_modelo}_RMSE_normalizado": metricas["RMSE_normalizado"],
                    f"{nome_modelo}_MAE_wm2": metricas["MAE_wm2"],
                    f"{nome_modelo}_RMSE_wm2": metricas["RMSE_wm2"],
                    f"{nome_modelo}_nRMSE_percentual_wm2": metricas["nRMSE_percentual_wm2"],
                    f"{nome_modelo}_R2_wm2": metricas["R2_wm2"],
                })
            # The prespecified primary metric is MAE in W/m2.
            linha_resumo["Melhor_Modelo_MAE"] = min(
                res["metricas_modelos"].items(),
                key=lambda item: item[1]["MAE_wm2"],
            )[0]
            resumo.append(linha_resumo)
            estatisticas_horarias.append(res["estatisticas_horarias"])

    df_resumo = pd.DataFrame(resumo)
    df_resumo.to_csv(resultados_dir / "resumo_localidades.csv", index=False)
    df_estatisticas_horarias = pd.DataFrame(estatisticas_horarias)
    df_estatisticas_horarias.to_csv(
        resultados_dir / "estatisticas_horarias.csv",
        index=False,
    )

    print("\n" + "="*60)
    print("RESUMO POR LOCALIDADE")
    print("="*60)
    print(df_resumo.to_string(index=False))
    print("\nEstatisticas horarias de GHI:")
    print(df_estatisticas_horarias.to_string(index=False))

    print("\n[OK] Pipeline finalizado!")
    print(f"[INFO] Resultados salvos em: {resultados_dir.absolute()}")
    print(f"[INFO] Metricas gerais: {resultados_dir / 'metricas_geral.csv'}")
    print(f"[INFO] Resumo: {resultados_dir / 'resumo_localidades.csv'}")
    print(f"[INFO] Comparacao com climatologia: {resultados_dir / 'comparacao_climatologia.csv'}")
    print(f"[INFO] Protocolo temporal: {resultados_dir / 'protocolo_temporal.csv'}")
    print(f"[INFO] Estatisticas horarias: {resultados_dir / 'estatisticas_horarias.csv'}")
    return df_resumo


def _reduzir_resultado_para_consolidacao(resultado: dict) -> dict:
    """Release large objects after saving the site results."""
    chaves = {
        "localidade",
        "pais",
        "lat",
        "lon",
        "frequencia_modelagem",
        "metricas_modelos",
        "metricas_repeticoes",
        "feature_columns",
        "target_transform",
        "inicio_treino",
        "fim_treino",
        "inicio_teste",
        "fim_teste",
        "n_treino",
        "n_teste",
        "estatisticas_horarias",
    }
    return {chave: valor for chave, valor in resultado.items() if chave in chaves}


def _worker_treinar_localidade(conexao, kwargs: dict) -> None:
    """Run one site in a short-lived process and return only compact results."""
    try:
        resultado = treinar_localidade(**kwargs, reter_modelos=False)
        conexao.send(("ok", _reduzir_resultado_para_consolidacao(resultado)))
    except BaseException as exc:  # Propagate worker failures to the parent process.
        conexao.send(
            (
                "erro",
                {
                    "mensagem": str(exc),
                    "tipo": type(exc).__name__,
                    "traceback": traceback.format_exc(),
                },
            )
        )
    finally:
        conexao.close()


def salvar_manifesto_execucao(
    frequencia_modelagem: str,
    repeticoes_redes: int,
    seed_base: int,
) -> None:
    """Record the inputs, code, environment and protocol for the combined run."""
    from solar_forecasting.utils.reproducibility import salvar_manifesto

    resultados_dir = caminho_resultados_frequencia(frequencia_modelagem)
    arquivos_entrada = [
        OUTPUT_DIR / f"{nome_arquivo(local['nome'])}.csv" for local in LOCALIDADES
    ]
    arquivos_entrada.extend(
        [
            Path(__file__),
            Path(__file__).resolve().parents[2] / "solar_forecasting/experiments/reevaluate_saved_models.py",
            Path(__file__).resolve().parents[2] / "requirements.txt",
            Path(__file__).resolve().parents[2] / 'solar_forecasting/data_preparation/preprocessing.py',
            Path(__file__).resolve().parents[2] / 'solar_forecasting/data_preparation/features.py',
            Path(__file__).resolve().parents[2] / 'solar_forecasting/models/__init__.py',
            Path(__file__).resolve().parents[2] / 'solar_forecasting/reporting/metrics.py',
            Path(__file__).resolve().parents[2] / 'solar_forecasting/models/baselines/baselines.py',
        ]
    )
    salvar_manifesto(
        resultados_dir / "manifesto_execucao.json",
        arquivos_entrada=arquivos_entrada,
        configuracao={
            "frequencia": frequencia_modelagem,
            "train_ratio": 0.8,
            "horizonte_passos": 1,
            "modo_previsao": "walk_forward_modelo_fixo_com_observacao_t",
            "repeticoes_redes": repeticoes_redes,
            "seed_base": seed_base,
            "metrica_primaria": "MAE_wm2",
            "referencia_primaria": "Climatologia",
            "quantizacao_modelagem": False,
            "status_inferencia": "retrospectiva_exploratoria",
        },
        seed=seed_base,
        raiz_projeto=Path(__file__).resolve().parents[2],
        metadados={
            "observacao": (
                "A janela de 2024 ja foi inspecionada durante o desenvolvimento; "
                "os resultados nao constituem confirmacao prospectiva independente."
            )
        },
    )


def executar_lote_modelagem(
    frequencia_modelagem: str,
    verbose: bool = True,
    forcar_download: bool = False,
    repeticoes_redes: int = 5,
    seed_base: int = 42,
    gerar_figuras: bool = True,
    isolar_localidades: bool = True,
) -> list[dict]:
    """Train the site models and combine results for one time resolution."""
    resultados_dir = caminho_resultados_frequencia(frequencia_modelagem)
    resultados_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "="*60)
    print(f"ESCALA DE MODELAGEM: {frequencia_modelagem.upper()}")
    print("="*60)

    resultados = []
    for local in LOCALIDADES:
        try:
            parametros = {
                "local": local,
                "verbose": verbose,
                "forcar_download": forcar_download,
                "frequencia_modelagem": frequencia_modelagem,
                "repeticoes_redes": repeticoes_redes,
                "seed_base": seed_base,
                "gerar_figuras": gerar_figuras,
            }
            if isolar_localidades:
                contexto = mp.get_context("spawn")
                conexao_pai, conexao_filho = contexto.Pipe(duplex=False)
                processo = contexto.Process(
                    target=_worker_treinar_localidade,
                    args=(conexao_filho, parametros),
                    name=f"ghi-{nome_arquivo(local['nome'])}",
                )
                processo.start()
                conexao_filho.close()
                try:
                    status, payload = conexao_pai.recv()
                except EOFError as exc:
                    processo.join()
                    raise RuntimeError(
                        f"Subprocesso terminou sem resultado (exit code {processo.exitcode})."
                    ) from exc
                finally:
                    conexao_pai.close()
                processo.join()
                if status == "erro":
                    raise RuntimeError(
                        f"{payload['tipo']}: {payload['mensagem']}\n{payload['traceback']}"
                    )
                if processo.exitcode != 0:
                    raise RuntimeError(
                        f"Subprocesso terminou com exit code {processo.exitcode}."
                    )
                resultado = payload
            else:
                resultado = _reduzir_resultado_para_consolidacao(
                    treinar_localidade(**parametros, reter_modelos=False)
                )
            resultados.append(resultado)
            gc.collect()
        except Exception as e:
            # Collect failures so the report identifies every affected site.
            print(f"  ERRO ao processar {local['nome']}: {e}")
            resultados.append({
                "localidade": local["nome"],
                "pais": local["pais"],
                "lat": local["lat"],
                "lon": local["lon"],
                "frequencia_modelagem": frequencia_modelagem,
                "erro": str(e),
            })

    # Avoid writing partial tables that could be mistaken for complete results.
    erros = [res for res in resultados if "erro" in res]
    if erros:
        print("\n" + "="*60)
        print("EXECUCAO INTERROMPIDA")
        print("="*60)
        print("Uma ou mais localidades falharam. Nenhuma tabela final sera gerada.")
        for erro in erros:
            print(f"  - {erro['localidade']}: {erro['erro']}")
        raise SystemExit(
            "Corrija a coleta NLR/NSRDB antes de regenerar metricas, notebooks ou relatorios."
        )

    consolidar_resultados(resultados, resultados_dir)

    salvar_manifesto_execucao(frequencia_modelagem, repeticoes_redes, seed_base)
    return resultados


def main():
    """Parse the requested mode and coordinate all ten sites."""
    # Allow validation, collection and training to run independently.
    parser = argparse.ArgumentParser(
        description=(
            "Avalia baselines, XGBoost, MLP, RNN, LSTM e vizinhos historicos "
            "para previsao de GHI em todas as localidades."
        )
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Mostrar saida detalhada durante o processamento.",
    )
    parser.add_argument(
        "--forcar-download",
        action="store_true",
        help="Ignora CSVs locais e baixa novamente todos os dados pela API NLR/NSRDB.",
    )
    parser.add_argument(
        "--validar-dados",
        action="store_true",
        help="Apenas valida a origem dos CSVs locais, sem treinar os modelos.",
    )
    parser.add_argument(
        "--somente-download",
        action="store_true",
        help="Baixa e valida os CSVs das localidades sem treinar os modelos.",
    )
    parser.add_argument(
        "--frequencia",
        choices=["diaria", "mensal", "ambas"],
        default="diaria",
        help="Escala temporal da modelagem. Use 'ambas' para rodar diaria e mensal.",
    )
    parser.add_argument(
        "--repeticoes-redes",
        type=int,
        default=3,
        help="Numero de sementes para MLP, RNN e LSTM (padrao: 5).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Semente inicial reproduzivel (padrao: 42).",
    )
    parser.add_argument(
        "--sem-figuras",
        action="store_true",
        help="Nao gera o grande conjunto de figuras por localidade.",
    )
    parser.add_argument(
        "--somente-consolidar",
        action="store_true",
        help=(
            "Revalida e consolida previsoes existentes sem treinar novamente; "
            "util para retomar um lote interrompido."
        ),
    )
    args = parser.parse_args()
    if args.repeticoes_redes < 1:
        parser.error("--repeticoes-redes deve ser positivo")

    from solar_forecasting.utils.reproducibility import definir_seed_global

    definir_seed_global(args.seed, configurar_tensorflow=False)
    
    # Prepare the directory structure shared by all modes.
    criar_pastas()
    RESULTADOS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTADOS_MENSAIS_DIR.mkdir(parents=True, exist_ok=True)
    
    print("="*60)
    print("TREINAMENTO DE MODELOS PARA TODAS AS LOCALIDADES")
    print("="*60)
    print(f"\nTotal de localidades: {len(LOCALIDADES)}")
    print("\nLocalidades:")
    for i, local in enumerate(LOCALIDADES, 1):
        print(f"  {i}. {local['nome']} ({local['pais']})")

    # Audit the local files without downloading data or starting training.
    if args.validar_dados:
        print("\nValidando CSVs locais em data/raw/ev_sites/...")
        invalidos = []
        # Check both CSV contents and the hash recorded in the manifest.
        manifesto = (
            pd.read_csv(MANIFESTO_DADOS)
            if MANIFESTO_DADOS.exists()
            else pd.DataFrame()
        )
        colunas_manifesto_validas = {"arquivo", "sha256"}.issubset(manifesto.columns)
        for local in LOCALIDADES:
            arquivo = OUTPUT_DIR / f"{nome_arquivo(local['nome'])}.csv"
            valido, motivo = validar_csv_nrel_localidade(arquivo, local)
            # Each site must have one unambiguous file and checksum.
            if not colunas_manifesto_validas:
                valido = False
                motivo = "manifesto SHA-256 ausente ou com colunas invalidas"
            else:
                registro_manifesto = manifesto.loc[
                    manifesto["arquivo"] == arquivo.name
                ]
                if len(registro_manifesto) != 1:
                    valido = False
                    motivo = "arquivo ausente ou duplicado no manifesto SHA-256"
                elif registro_manifesto.iloc[0]["sha256"] != calcular_sha256(arquivo):
                    valido = False
                    motivo = "hash SHA-256 diverge do manifesto"
            status = "OK" if valido else "INVALIDO"
            print(f"  [{status}] {local['nome']}: {motivo}")
            if not valido:
                invalidos.append((local["nome"], motivo))

        if invalidos:
            raise SystemExit(
                "\nValidacao falhou: ha CSVs locais sem proveniencia NLR/NSRDB valida. "
                "Execute `python -m solar_forecasting.experiments.train_all_sites --forcar-download` "
                "para baixar novamente pela API."
            )

        print("\n[OK] Todos os CSVs locais foram validados como NLR/NSRDB.")
        return []

    # Refresh the CSVs and manifest without training models.
    if args.somente_download:
        print("\nBaixando e validando CSVs oficiais sem treinar os modelos...")
        for local in LOCALIDADES:
            arquivo = OUTPUT_DIR / f"{nome_arquivo(local['nome'])}.csv"
            if args.forcar_download:
                coletar_localidade_nrel(local, arquivo)
            else:
                carregar_ou_coletar_localidade(local)

        gerar_manifesto_dados()
        print(f"  Manifesto SHA-256 salvo em: {MANIFESTO_DADOS}")
        print("\n[OK] Download e validacao das 10 localidades concluidos.")
        return []
    
    # Record the experiment's source CSVs after successful execution.
    gerar_manifesto_dados()
    print(f"\n[OK] Manifesto SHA-256 atualizado em: {MANIFESTO_DADOS}")

    frequencias = ["diaria", "mensal"] if args.frequencia == "ambas" else [args.frequencia]
    resultados_por_frequencia = {}
    for frequencia_modelagem in frequencias:
        if args.somente_consolidar:
            resultados = [
                reconstruir_resultado_localidade(local, frequencia_modelagem)
                for local in LOCALIDADES
            ]
            consolidar_resultados(
                resultados,
                caminho_resultados_frequencia(frequencia_modelagem),
            )
            salvar_manifesto_execucao(
                frequencia_modelagem,
                args.repeticoes_redes,
                args.seed,
            )
            resultados_por_frequencia[frequencia_modelagem] = resultados
        else:
            resultados_por_frequencia[frequencia_modelagem] = executar_lote_modelagem(
                frequencia_modelagem,
                verbose=args.verbose,
                forcar_download=args.forcar_download,
                repeticoes_redes=args.repeticoes_redes,
                seed_base=args.seed,
                gerar_figuras=not args.sem_figuras,
            )
    
    return resultados_por_frequencia


# Imports must never start a download or a training run.
if __name__ == "__main__":
    main()

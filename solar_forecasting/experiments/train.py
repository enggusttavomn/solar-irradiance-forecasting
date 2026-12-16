"""Train and evaluate models on one GHI series.

Use the shared package to load, transform, split and model the series.
The script and notebooks then use the same metric and output routines.
"""

from __future__ import annotations


# Keep package imports available when the script runs directly.
import sys as _sys
from pathlib import Path as _Path

_RAIZ_REPOSITORIO = _Path(__file__).resolve().parents[2]
if str(_RAIZ_REPOSITORIO) not in _sys.path:
    _sys.path.insert(0, str(_RAIZ_REPOSITORIO))

import argparse
import warnings
from pathlib import Path

import pandas as pd

from solar_forecasting.utils.paths import directory_name
from solar_forecasting.reporting.metrics import calcular_metricas, desnormalizar_ghi, salvar_metricas, salvar_previsoes
from solar_forecasting.models.baselines.baselines import normalizar_previsoes_fisicas, prever_baselines
from solar_forecasting.utils.config import PASTA_FIGURAS, PASTA_METRICAS, PASTA_MODELOS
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
from solar_forecasting.data_preparation.preprocessing import carregar_serie_ghi, preparar_serie_temporal
from solar_forecasting.utils.helpers import criar_pastas


# Keep the terminal focused on progress and evaluation metrics.
warnings.filterwarnings("ignore")


def executar_pipeline(
    data_path: str | Path | None = None,
    gerar_graficos: bool = True,
    frequencia_modelagem: str = "diaria",
) -> dict[str, object]:
    """Run the pipeline on an input file or discover one in the default directories.

    Set gerar_graficos to False to skip figures. Set frequencia_modelagem
    to diaria for daily observations or mensal for monthly observations.
    Return a dictionary of metrics, prepared data, forecasts and fitted models.
    """
    # Create output directories before the first artifact is written.
    criar_pastas()
    frequency_dir = directory_name(frequencia_modelagem)
    pasta_metricas = PASTA_METRICAS / frequency_dir
    pasta_figuras = PASTA_FIGURAS / frequency_dir
    pasta_modelos = PASTA_MODELOS / "single_series" / frequency_dir
    for pasta in (pasta_metricas, pasta_figuras, pasta_modelos):
        pasta.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print(f"TREINAMENTO PRINCIPAL - PREVISAO {frequencia_modelagem.upper()} DE GHI")
    print("=" * 60)

    print("\n[1/5] Carregando serie de GHI...")
    # The loader cleans observations and aggregates them to daily values.
    serie_ghi = carregar_serie_ghi(data_path)
    print(f"      Observacoes carregadas: {len(serie_ghi)}")

    print("[2/5] Preparando features temporais...")
    # Scale the series and align each feature row with its next target.
    output_features = pasta_metricas / "ghi_features.csv"
    preparation = preparar_serie_temporal(
        serie_ghi,
        output_path=output_features,
        frequencia_modelagem=frequencia_modelagem,
    )
    dados = preparation.dados_modelagem
    feature_columns = preparation.feature_columns

    # The split follows time order. Only the test rows are needed to map
    # forecasts back to dates, so discard the extra training frame.
    X_train, X_test, y_train, y_test, dados_treino, dados_teste = dividir_treino_teste_temporal(
        dados,
        feature_columns,
        target_column="ghi_alvo",
        train_ratio=0.8,
    )
    # Label figures and CSV rows by the target date, one step after the inputs.
    datas_teste = pd.to_datetime(dados_teste["data_alvo"]).reset_index(drop=True)
    y_test_reset = y_test.reset_index(drop=True)

    print("[3/5] Treinando modelos...")
    # Give each learned model the same training rows and targets.
    treinadores = {
        "XGBoost": (treinar_xgboost, pasta_modelos / "xgboost_ghi.joblib"),
        "MLP": (treinar_mlp, pasta_modelos / "mlp_ghi.joblib"),
        "RNN": (treinar_rnn, pasta_modelos / "rnn_ghi.keras"),
        "LSTM": (treinar_lstm, pasta_modelos / "lstm_ghi.keras"),
        "VizinhosHistoricos": (
            treinar_vizinhos_historicos,
            pasta_modelos / "vizinhos_historicos_ghi.joblib",
        ),
    }
    modelos = {}
    for nome_modelo, (treinador, _) in treinadores.items():
        print(f"      Treinando {nome_modelo}...")
        modelos[nome_modelo] = treinador(X_train, y_train)

    # Clip extrapolating regressors to the normalized [0, 1] range.
    predicoes = {
        nome_modelo: pd.Series(modelo.predict(X_test), index=y_test.index).clip(0, 1).reset_index(drop=True)
        for nome_modelo, modelo in modelos.items()
    }
    y_test_original = dados_teste["ghi_alvo_original"].reset_index(drop=True)
    baselines_original = prever_baselines(
        dados_treino,
        dados_teste,
        frequencia=frequencia_modelagem,
    )
    predicoes.update(
        normalizar_previsoes_fisicas(
            baselines_original,
            preparation.quantization_params,
        )
    )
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

    print("[4/5] Salvando modelos, metricas e previsoes...")
    # Save the models and tables even when plotting is disabled.
    for nome_modelo, modelo in modelos.items():
        salvar_modelo(modelo, treinadores[nome_modelo][1])

    # Evaluate each forecast vector with the same metric definitions.
    metricas = []
    for nome_modelo in predicoes:
        metricas_modelo = calcular_metricas(
            y_test_reset,
            predicoes[nome_modelo],
            nome_modelo,
            sufixo="normalizado",
        )
        metricas_modelo.update(
            calcular_metricas(
                y_test_original,
                predicoes_original[nome_modelo],
                nome_modelo,
                sufixo="wm2",
            )
        )
        metricas.append(metricas_modelo)
    df_metricas = salvar_metricas(metricas, pasta_metricas / "metricas_modelos.csv")
    salvar_previsoes(
        datas_teste,
        y_test_reset,
        predicoes,
        pasta_metricas,
        y_true_original=y_test_original,
        predicoes_original=predicoes_original,
    )

    # Allow headless runs and tests to skip plotting.
    if gerar_graficos:
        print("[5/5] Gerando graficos...")
        salvar_graficos(datas_teste, y_test_reset, predicoes, pasta_figuras / "normalized")
        salvar_graficos(
            datas_teste,
            y_test_original,
            predicoes_original,
            pasta_figuras / "wm2",
            y_label=f"GHI medio {frequencia_modelagem} (W/m2)",
            titulo_sufixo=" - escala real",
        )
    else:
        print("[5/5] Geracao de graficos ignorada.")

    print("\nMetricas:")
    print(df_metricas.to_string(index=False))
    print("\n[OK] Pipeline finalizado.")

    # Expose results to callers that run the pipeline programmatically.
    return {
        "metricas": df_metricas,
        "dados_modelagem": dados,
        "predicoes": predicoes,
        "modelos": modelos,
    }


def main() -> dict[str, object]:
    """Parse command-line options and run the pipeline."""
    # argparse builds the usage text for --help.
    parser = argparse.ArgumentParser(description="Treina XGBoost, MLP, RNN e LSTM para previsao diaria ou mensal de GHI.")
    parser.add_argument(
        "--data-path",
        type=Path,
        default=None,
        help="Caminho opcional para CSV, Excel ou Parquet com colunas de data e GHI.",
    )
    parser.add_argument(
        "--sem-graficos",
        action="store_true",
        help="Executa o treino sem gerar figuras PNG.",
    )
    parser.add_argument(
        "--frequencia",
        choices=["diaria", "mensal"],
        default="diaria",
        help="Escala temporal da modelagem: diaria ou mensal.",
    )
    args = parser.parse_args()
    return executar_pipeline(
        args.data_path,
        gerar_graficos=not args.sem_graficos,
        frequencia_modelagem=args.frequencia,
    )


# Importing this module must never start training.
if __name__ == "__main__":
    main()

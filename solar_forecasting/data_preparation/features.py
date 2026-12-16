"""Convert GHI time series into one-step-ahead examples for tabular models.

Each row pairs a forecast origin with the irradiance measured one period later.
Predictors combine observations available at the forecast origin with optional calendar
features for the target date.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def criar_features_temporais(
    dados: pd.DataFrame,
    lags: tuple[int, ...] = (1, 2, 3, 7),
    moving_windows: tuple[int, ...] = (3, 7, 30),
    periodo_label: str = "d",
    incluir_calendario: bool = True,
) -> tuple[pd.DataFrame, list[str]]:
    """Build lagged GHI, rolling means and next-period targets.

    Pass a time-ordered table with ``data``, ``ghi``, ``ghi_normalizado`` and
    ``ghi_quantizado``. The lag and window lengths count periods. Set ``periodo_label``
    to ``d`` for days or ``m`` for months. With ``incluir_calendario`` enabled, the
    target date supplies the seasonal phase.

    The function returns the complete rows and the list of predictor columns. A row at t
    predicts t+1, so ``ghi_t-1`` denotes the measurement at t.
    """
    colunas_obrigatorias = {"data", "ghi", "ghi_normalizado", "ghi_quantizado"}
    faltantes = sorted(colunas_obrigatorias - set(dados.columns))
    if faltantes:
        raise ValueError(f"Colunas obrigatorias ausentes: {', '.join(faltantes)}")
    if periodo_label not in {"d", "m"}:
        raise ValueError("periodo_label deve ser 'd' ou 'm'.")
    if len(set(lags)) != len(lags) or len(set(moving_windows)) != len(moving_windows):
        raise ValueError("Lags e janelas moveis nao podem conter duplicatas.")

    # Work on a copy to keep the caller's time series unchanged.
    dados = dados.copy()
    dados["data"] = pd.to_datetime(dados["data"])
    feature_columns: list[str] = []

    # Lags count back from the target. For lag 1 the shift is zero.
    for lag in lags:
        coluna = f"ghi_t-{lag}"
        dados[coluna] = dados["ghi_normalizado"].shift(lag - 1)
        feature_columns.append(coluna)

    # Require a full window so every mean uses the same number of observations.
    for janela in moving_windows:
        coluna = f"ghi_media_movel_{janela}{periodo_label}"
        dados[coluna] = dados["ghi_normalizado"].rolling(
            window=janela,
            min_periods=janela,
        ).mean()
        feature_columns.append(coluna)

    # Align the next period with this origin. The normalized target is used in training. Retain
    # quantized and raw GHI for auditing.
    dados["data_alvo"] = dados["data"].shift(-1)
    dados["ghi_alvo"] = dados["ghi_normalizado"].shift(-1)
    dados["ghi_alvo_quantizado"] = dados["ghi_quantizado"].shift(-1)
    dados["ghi_alvo_original"] = dados["ghi"].shift(-1)

    # The target date is known in advance. Sine and cosine keep dates on either side of New Year
    # close in feature space.
    if incluir_calendario:
        if periodo_label == "m":
            fase = 2 * np.pi * (dados["data_alvo"].dt.month - 1) / 12
            nomes = ("mes_alvo_sin", "mes_alvo_cos")
        else:
            fase = 2 * np.pi * (dados["data_alvo"].dt.dayofyear - 1) / 365.2425
            nomes = ("dia_ano_alvo_sin", "dia_ano_alvo_cos")
        dados[nomes[0]] = np.sin(fase)
        dados[nomes[1]] = np.cos(fase)
        feature_columns.extend(nomes)

    # Discard incomplete windows and rows with no observed next-period target.
    dados = dados.dropna(subset=feature_columns + ["ghi_alvo"]).reset_index(drop=True)
    return dados, feature_columns


def dividir_treino_teste_temporal(
    dados: pd.DataFrame,
    feature_columns: list[str],
    target_column: str = "ghi_alvo",
    train_ratio: float = 0.8,
):
    """Split time-ordered examples into earlier training and later test samples.

    Use the first ``train_ratio`` fraction of the rows for training. Select predictors
    with ``feature_columns`` and the response with ``target_column``. The return order
    is ``X_train, X_test, y_train, y_test, dados_treino, dados_teste``.
    """
    if not 0 < train_ratio < 1:
        raise ValueError("train_ratio deve estar entre 0 e 1.")

    # Round down to a whole number of training examples.
    train_size = int(len(dados) * train_ratio)
    if train_size == 0 or train_size == len(dados):
        raise ValueError("A serie nao tem observacoes suficientes para treino e teste.")

    # Slice by row position to preserve the time order.
    dados_treino = dados.iloc[:train_size].copy()
    dados_teste = dados.iloc[train_size:].copy()

    # Keep the target separate from the model inputs.
    X_train = dados_treino[feature_columns]
    X_test = dados_teste[feature_columns]
    y_train = dados_treino[target_column]
    y_test = dados_teste[target_column]

    return X_train, X_test, y_train, y_test, dados_treino, dados_teste

"""Time-series baselines for evaluating GHI forecasts."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _mapa_observacoes(dados: pd.DataFrame) -> dict[pd.Timestamp, float]:
    datas = pd.to_datetime(dados["data"]).dt.normalize()
    valores = pd.to_numeric(dados["ghi"], errors="raise").astype(float)
    return dict(zip(datas, valores, strict=True))


def _data_ano_anterior(data: pd.Timestamp) -> pd.Timestamp:
    """Return the corresponding date a year earlier, handling February 29."""
    try:
        return data.replace(year=data.year - 1)
    except ValueError:
        return data.replace(year=data.year - 1, day=28)


def prever_baselines(
    dados_treino: pd.DataFrame,
    dados_teste: pd.DataFrame,
    frequencia: str,
) -> dict[str, pd.Series]:
    """Generate persistence, seasonal naïve and climatology forecasts.

    Fit climatology only on training targets. At each walk-forward origin, the seasonal
    method uses the corresponding observation from the previous year, which is already
    available by that origin.
    """
    if frequencia not in {"diaria", "mensal"}:
        raise ValueError("frequencia deve ser 'diaria' ou 'mensal'.")
    obrigatorias = {"data", "data_alvo", "ghi", "ghi_alvo_original"}
    for nome, frame in (("treino", dados_treino), ("teste", dados_teste)):
        faltantes = sorted(obrigatorias - set(frame.columns))
        if faltantes:
            raise ValueError(f"Colunas ausentes em {nome}: {', '.join(faltantes)}")

    indice_saida = dados_teste.index
    persistencia = pd.Series(
        dados_teste["ghi"].to_numpy(dtype=float),
        index=indice_saida,
        dtype=float,
    )

    historico = pd.concat([dados_treino, dados_teste], axis=0)
    observacoes = _mapa_observacoes(historico)
    datas_alvo = pd.to_datetime(dados_teste["data_alvo"]).dt.normalize()
    sazonal = []
    for data in datas_alvo:
        anterior = _data_ano_anterior(data)
        if frequencia == "mensal":
            # Monthly observations use month-end timestamps. A calendar offset accounts for
            # leap years, unlike a fixed 365-day shift.
            anterior = data - pd.offsets.DateOffset(years=1)
            anterior = anterior + pd.offsets.MonthEnd(0)
        if anterior not in observacoes:
            raise ValueError(f"Historico sazonal indisponivel para {data.date()}.")
        sazonal.append(observacoes[anterior])

    alvos_treino = pd.DataFrame(
        {
            "data": pd.to_datetime(dados_treino["data_alvo"]),
            "ghi": dados_treino["ghi_alvo_original"].to_numpy(dtype=float),
        }
    )
    if frequencia == "mensal":
        chave_treino = alvos_treino["data"].dt.month
        chave_teste = datas_alvo.dt.month
    else:
        chave_treino = alvos_treino["data"].dt.strftime("%m-%d")
        chave_teste = datas_alvo.dt.strftime("%m-%d")
    medias = alvos_treino.groupby(chave_treino)["ghi"].mean()
    climatologia = pd.Series(chave_teste.map(medias).to_numpy(), index=indice_saida, dtype=float)
    if climatologia.isna().any():
        # February 29 may have no matching day in the training history.
        climatologia = climatologia.fillna(float(alvos_treino["ghi"].mean()))

    return {
        "Persistencia": persistencia,
        "SazonalIngenuo": pd.Series(sazonal, index=indice_saida, dtype=float),
        "Climatologia": climatologia,
    }


def normalizar_previsoes_fisicas(
    previsoes: dict[str, pd.Series],
    parametros: dict[str, float],
) -> dict[str, pd.Series]:
    """Convert baseline forecasts from W/m² to the continuous training scale."""
    minimo = float(parametros["min"])
    maximo = float(parametros["max"])
    amplitude = maximo - minimo
    if np.isclose(amplitude, 0.0):
        return {nome: pd.Series(np.zeros(len(valores))) for nome, valores in previsoes.items()}
    return {
        nome: ((pd.Series(valores).reset_index(drop=True) - minimo) / amplitude).clip(0, 1)
        for nome, valores in previsoes.items()
    }

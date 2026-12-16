"""Quantize TimesNet inputs uniformly after min-max scaling.

Targets stay continuous on the fitted training scale. For N levels, clip
each scaled input x to [0, 1] and compute rint(x * (N - 1)) / (N - 1).
NumPy rounds ties to the nearest even integer. Callers fit the scales.
"""

from __future__ import annotations

from dataclasses import dataclass, fields

import numpy as np
import pandas as pd

from solar_forecasting.experiments.multiresolution_experiment import JanelasDiretas


def _validar_niveis(niveis: int | None) -> int | None:
    if niveis is None:
        return None
    if isinstance(niveis, (bool, np.bool_)) or not isinstance(niveis, (int, np.integer)):
        raise ValueError("niveis deve ser None ou um inteiro maior ou igual a 2.")
    niveis = int(niveis)
    if niveis < 2:
        raise ValueError("niveis deve ser None ou um inteiro maior ou igual a 2.")
    try:
        passo_inverso = float(niveis - 1)
    except OverflowError as erro:
        raise ValueError("niveis excede a representacao numerica finita.") from erro
    if not np.isfinite(passo_inverso):
        raise ValueError("niveis excede a representacao numerica finita.")
    return niveis


def _entrada_finita(x_normalizado: np.ndarray) -> np.ndarray:
    valores = np.asarray(x_normalizado)
    if valores.dtype.kind not in "fiu" or not np.isfinite(valores).all():
        raise ValueError("As entradas normalizadas devem ser numeros reais finitos.")
    return valores


def quantizar_entradas(x_normalizado: np.ndarray, niveis: int | None) -> np.ndarray:
    """Apply the same input mapping during training and inference.

    Quantization returns a new float32 array. Passing None returns an exact
    copy, preserving dtype and values outside [0, 1]. Both modes reject
    nonfinite inputs. For values already in range, the maximum rounding
    error is 1 / (2 * (N - 1)) before conversion to float32.
    """

    niveis = _validar_niveis(niveis)
    valores = _entrada_finita(x_normalizado)
    if niveis is None:
        return valores.copy()
    # Clip before casting to avoid overflow for wider finite inputs.
    # Use float64 arithmetic for rounding at bin boundaries.
    limitados = np.clip(valores, 0.0, 1.0).astype(np.float64, copy=False)
    fator = float(niveis - 1)
    return (np.rint(limitados * fator) / fator).astype(np.float32)


@dataclass(frozen=True)
class JanelasDiretasQuantizadas(JanelasDiretas):
    """Keep raw data and metadata intact and quantize only normalized inputs."""

    niveis: int | None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        object.__setattr__(self, "niveis", _validar_niveis(self.niveis))

    def normalizar(self, escalas: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        x, y = super().normalizar(escalas)
        return quantizar_entradas(x, self.niveis), y


def aplicar_quantizacao(janelas: JanelasDiretas, niveis: int | None) -> JanelasDiretasQuantizadas:
    """Wrap the original windows in the training interface.

    Share raw arrays without writing to them. The inherited inverse scale
    returns continuous forecasts. Changing the level count replaces the
    mapping so repeated calls never quantize an already quantized value.
    """

    if not isinstance(janelas, JanelasDiretas):
        raise TypeError("janelas deve ser uma instancia de JanelasDiretas.")
    niveis = _validar_niveis(niveis)
    dados = {campo.name: getattr(janelas, campo.name) for campo in fields(JanelasDiretas)}
    return JanelasDiretasQuantizadas(**dados, niveis=niveis)


def normalizar_entradas(
    janelas: JanelasDiretas, escalas: pd.DataFrame, niveis: int | None
) -> np.ndarray:
    """Prepare inputs using the supplied site scales without reading targets.

    Match the min-max formula and dtype of JanelasDiretas. Reject missing
    site IDs, duplicate or nonfinite scales and nonpositive ranges.
    """

    niveis = _validar_niveis(niveis)
    obrigatorias = {"localidade_id", "minimo_treino_wm2", "amplitude_escala_wm2"}
    if not obrigatorias.issubset(escalas.columns):
        raise ValueError("Escalas sem ID, minimo ou amplitude obrigatorios.")
    if escalas["localidade_id"].duplicated().any():
        raise ValueError("Informe uma unica escala por localidade.")
    ids = np.asarray(janelas.localidade_id)
    if ids.dtype.kind not in "iu" or (ids < 0).any():
        raise ValueError("IDs de localidade devem ser inteiros nao negativos.")
    por_id = escalas.set_index("localidade_id")
    if not set(ids).issubset(set(por_id.index)):
        raise ValueError("Ha localidade sem escala ajustada.")
    valores = escalas[["minimo_treino_wm2", "amplitude_escala_wm2"]].to_numpy(dtype=float)
    if not np.isfinite(valores).all() or (valores[:, 1] <= 0).any():
        raise ValueError("Escalas devem ser finitas e ter amplitude positiva.")
    minimo = por_id.loc[ids, "minimo_treino_wm2"].to_numpy(dtype=np.float32)
    amplitude = por_id.loc[ids, "amplitude_escala_wm2"].to_numpy(dtype=np.float32)
    if not np.isfinite(minimo).all() or not np.isfinite(amplitude).all() or (amplitude <= 0).any():
        raise ValueError("Escalas devem ser representaveis em float32 com amplitude positiva.")
    x_bruto = _entrada_finita(janelas.x_bruto)
    x = (x_bruto.astype(np.float32) - minimo[:, None]) / amplitude[:, None]
    return quantizar_entradas(x.astype(np.float32, copy=False), niveis)


def diagnosticar_quantizacao(x_normalizado: np.ndarray, niveis: int | None) -> dict[str, int | float | None]:
    """Count altered and clipped input elements independently of targets.

    abaixo_zero and acima_um count original values outside [0, 1].
    saturados counts actual clipping and is zero for the unquantized
    control. Empty arrays have zero fractions. Inputs remain unchanged.
    """

    niveis = _validar_niveis(niveis)
    original = _entrada_finita(x_normalizado)
    quantizado = quantizar_entradas(original, niveis)
    total = int(original.size)
    alterados = int(np.count_nonzero(original != quantizado))
    abaixo_zero = int(np.count_nonzero(original < 0.0))
    acima_um = int(np.count_nonzero(original > 1.0))
    saturados = abaixo_zero + acima_um if niveis is not None else 0
    return {
        "niveis": niveis,
        "total": total,
        "alterados": alterados,
        "fracao_alterados": alterados / total if total else 0.0,
        "abaixo_zero": abaixo_zero,
        "acima_um": acima_um,
        "saturados": saturados,
        "fracao_saturados": saturados / total if total else 0.0,
    }


__all__ = [
    "JanelasDiretasQuantizadas",
    "aplicar_quantizacao",
    "diagnosticar_quantizacao",
    "normalizar_entradas",
    "quantizar_entradas",
]

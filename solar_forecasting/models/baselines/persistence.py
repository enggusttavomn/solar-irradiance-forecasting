"""Monthly persistence baseline for global horizontal irradiance."""

import numpy as np

from solar_forecasting.data_preparation.monthly_dataset import BaseMensalGlobal
from solar_forecasting.models.tabular.global_tabular_models import prever_baselines_mensais


def prever(base: BaseMensalGlobal) -> np.ndarray:
    """Predict each target using the last observed monthly GHI in W/m²."""

    return prever_baselines_mensais(base)["Persistencia"]


__all__ = ["prever"]

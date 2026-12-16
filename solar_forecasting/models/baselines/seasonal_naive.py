"""Annual seasonal naïve baseline for monthly irradiance."""

import numpy as np

from solar_forecasting.data_preparation.monthly_dataset import BaseMensalGlobal
from solar_forecasting.models.tabular.global_tabular_models import prever_baselines_mensais


def prever(base: BaseMensalGlobal) -> np.ndarray:
    """Predict each target from the GHI recorded 12 months earlier, in W/m²."""

    return prever_baselines_mensais(base)["SazonalIngenuo"]


__all__ = ["prever"]

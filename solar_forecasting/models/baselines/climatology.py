"""Estimate monthly GHI from historical means at each site."""

import numpy as np

from solar_forecasting.data_preparation.monthly_dataset import BaseMensalGlobal
from solar_forecasting.models.tabular.global_tabular_models import prever_baselines_mensais


def prever(base: BaseMensalGlobal) -> np.ndarray:
    """Predict from site and calendar-month means fitted to training targets only."""

    return prever_baselines_mensais(base)["Climatologia"]


__all__ = ["prever"]

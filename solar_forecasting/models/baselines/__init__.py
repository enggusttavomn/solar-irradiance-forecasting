"""Monthly persistence, annual seasonal naïve forecasts and climatology."""

from solar_forecasting.models.baselines.climatology import prever as prever_climatologia
from solar_forecasting.models.baselines.persistence import prever as prever_persistencia
from solar_forecasting.models.baselines.seasonal_naive import prever as prever_sazonal
from solar_forecasting.models.tabular.global_tabular_models import prever_baselines_mensais as prever_todas

__all__ = [
    "prever_climatologia",
    "prever_persistencia",
    "prever_sazonal",
    "prever_todas",
]

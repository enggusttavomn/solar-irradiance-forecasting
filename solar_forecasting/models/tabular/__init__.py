"""Models that use one tabular feature vector per forecast origin."""

from solar_forecasting.models.tabular.mlp import treinar as treinar_mlp
from solar_forecasting.models.tabular.xgboost import treinar as treinar_xgboost

__all__ = ["treinar_mlp", "treinar_xgboost"]

"""Global multilayer perceptron for tabular features."""

from solar_forecasting.models.tabular.global_tabular_models import salvar_modelo_joblib, treinar_mlp_global


treinar = treinar_mlp_global
salvar = salvar_modelo_joblib

__all__ = ["salvar", "treinar"]

"""Global DeepAR benchmark for the historical probabilistic study."""

from solar_forecasting.models.probabilistic.global_gluonts_models import DeepARGlobalGluonTS, carregar_modelo_global_gluonts, previsoes_para_dataframe


DeepAR = DeepARGlobalGluonTS
carregar = carregar_modelo_global_gluonts
para_dataframe = previsoes_para_dataframe

__all__ = ["DeepAR", "carregar", "para_dataframe"]

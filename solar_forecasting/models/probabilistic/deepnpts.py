"""Discrete DeepNPTS for the historical monthly forecasting study."""

from solar_forecasting.models.probabilistic.global_gluonts_models import DeepNPTSGlobalGluonTS, carregar_modelo_global_gluonts, previsoes_para_dataframe


DeepNPTS = DeepNPTSGlobalGluonTS
carregar = carregar_modelo_global_gluonts
para_dataframe = previsoes_para_dataframe


def redes_com_embeddings_registrados():
    """Load the registered embedding networks and defer importing PyTorch until use."""

    from solar_forecasting.models.probabilistic.registered_deepnpts_networks import DeepNPTSNetworkDiscreteRegistrada, DeepNPTSNetworkSmoothRegistrada

    return DeepNPTSNetworkDiscreteRegistrada, DeepNPTSNetworkSmoothRegistrada


__all__ = [
    "DeepNPTS",
    "carregar",
    "para_dataframe",
    "redes_com_embeddings_registrados",
]

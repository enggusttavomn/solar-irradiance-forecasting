"""Simple recurrent network for the global monthly benchmark."""

from solar_forecasting.models.recurrent.global_neural_models import construir_rede_global, prever_rede_global, salvar_rede_global, treinar_rede_global_com_validacao_temporal


def construir(**configuracao):
    """Build the RNN architecture shared across all sites."""

    return construir_rede_global("RNN", **configuracao)


def treinar(*args, **configuracao):
    """Select epochs chronologically and refit the RNN on the full pretest period."""

    return treinar_rede_global_com_validacao_temporal("RNN", *args, **configuracao)


prever = prever_rede_global
salvar = salvar_rede_global

__all__ = ["construir", "prever", "salvar", "treinar"]

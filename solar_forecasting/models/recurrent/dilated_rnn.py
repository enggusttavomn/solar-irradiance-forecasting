"""Monthly DilatedRNN with recurrent strides of 1, 2 and 4."""

from solar_forecasting.models.recurrent.global_neural_models import construir_rede_global, prever_rede_global, salvar_rede_global, treinar_rede_global_com_validacao_temporal


def construir(**configuracao):
    """Build a stack of three dilated recurrent layers."""

    return construir_rede_global("DILATEDRNN", **configuracao)


def treinar(*args, **configuracao):
    """Choose the epoch count and refit on all observations before testing."""

    return treinar_rede_global_com_validacao_temporal(
        "DILATEDRNN", *args, **configuracao
    )


prever = prever_rede_global
salvar = salvar_rede_global

__all__ = ["construir", "prever", "salvar", "treinar"]

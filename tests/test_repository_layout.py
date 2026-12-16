"""Contratos da camada publica reorganizada do projeto."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from solar_forecasting.models.probabilistic import DeepAR, DeepNPTS
from solar_forecasting.models.baselines.climatology import prever as climatologia
from solar_forecasting.models.baselines.persistence import prever as persistencia
from solar_forecasting.models.baselines.seasonal_naive import prever as sazonal
from solar_forecasting.models.tabular.global_tabular_models import prever_baselines_mensais
from solar_forecasting.data_preparation.monthly_dataset import carregar_base_mensal


RAIZ = Path(__file__).resolve().parents[1]


def test_cada_modelo_possui_modulo_publico_proprio() -> None:
    esperados = {
        "models/baselines/persistence.py",
        "models/baselines/seasonal_naive.py",
        "models/baselines/climatology.py",
        "models/tabular/xgboost.py",
        "models/tabular/mlp.py",
        "models/recurrent/rnn.py",
        "models/recurrent/lstm.py",
        "models/recurrent/dilated_rnn.py",
        "models/probabilistic/deepar.py",
        "models/probabilistic/deepnpts.py",
    }
    encontrados = {
        caminho.relative_to(RAIZ / "solar_forecasting").as_posix()
        for caminho in (RAIZ / "solar_forecasting" / "models").rglob("*.py")
        if caminho.name != "__init__.py"
    }
    assert esperados <= encontrados


def test_referencias_publicas_reproduzem_motor_canonico() -> None:
    base = carregar_base_mensal()
    canonicas = prever_baselines_mensais(base)
    np.testing.assert_allclose(persistencia(base), canonicas["Persistencia"])
    np.testing.assert_allclose(sazonal(base), canonicas["SazonalIngenuo"])
    np.testing.assert_allclose(climatologia(base), canonicas["Climatologia"])


def test_classes_probabilisticas_publicas_correspondem_aos_modelos() -> None:
    assert DeepAR.nome_modelo == "DeepAR"
    assert DeepNPTS.nome_modelo == "DeepNPTS"


def test_indice_de_artigos_aponta_para_os_manuscritos_reais() -> None:
    assert (RAIZ / "papers" / "ieee" / "paper.tex").is_file()
    assert (RAIZ / "papers" / "btsym26" / "main.tex").is_file()
    assert (RAIZ / "papers" / "unified_paper" / "main.tex").is_file()

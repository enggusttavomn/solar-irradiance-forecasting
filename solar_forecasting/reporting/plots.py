"""Plot forecast series and observed versus predicted irradiance."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def gerar_grafico_temporal(
    datas: pd.Series,
    y_true: pd.Series,
    predicoes: dict[str, pd.Series],
    caminho_saida: str | Path,
    y_label: str = "GHI normalizado",
    titulo_sufixo: str = "",
) -> None:
    """Compare observed and predicted values throughout the test period."""
    # Create the destination directory even when called outside the pipeline.
    caminho_saida = Path(caminho_saida)
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)

    # Plot observations in black and forecasts in the remaining colors.
    plt.figure(figsize=(12, 4.5))
    plt.plot(datas, y_true, label="Real", linewidth=2.2, color="black")
    for nome_modelo, y_pred in predicoes.items():
        plt.plot(datas, y_pred, label=nome_modelo, linewidth=1.8, alpha=0.85)

    plt.title(f"Serie temporal no conjunto de teste{titulo_sufixo}")
    plt.xlabel("Data")
    plt.ylabel(y_label)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    # Keep labels inside the figure and export at 300 dpi for the report.
    plt.savefig(caminho_saida, dpi=300)
    # Close each figure to release memory between batch exports.
    plt.close()


def gerar_grafico_real_vs_previsto(
    datas: pd.Series,
    y_true: pd.Series,
    y_pred: pd.Series,
    modelo: str,
    caminho_saida: str | Path,
    y_label: str = "GHI normalizado",
    titulo_sufixo: str = "",
) -> None:
    """Plot a single forecast against the observed series."""
    caminho_saida = Path(caminho_saida)
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)

    # Isolate one model so timing errors and missed peaks are easier to see.
    plt.figure(figsize=(11, 4))
    plt.plot(datas, y_true, label="Real", linewidth=2)
    plt.plot(datas, y_pred, label=f"Previsto - {modelo}", linewidth=2, alpha=0.85)
    plt.title(f"Valores reais vs previstos - {modelo}{titulo_sufixo}")
    plt.xlabel("Data")
    plt.ylabel(y_label)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=300)
    plt.close()


def gerar_grafico_dispersao(
    y_true: pd.Series,
    y_pred: pd.Series,
    modelo: str,
    caminho_saida: str | Path,
    eixo_label: str = "GHI",
    titulo_sufixo: str = "",
) -> None:
    """Compare one model with the line of perfect agreement."""
    caminho_saida = Path(caminho_saida)
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)

    # Use common limits for the line of perfect agreement between forecasts and observations.
    min_value = min(float(pd.Series(y_true).min()), float(pd.Series(y_pred).min()))
    max_value = max(float(pd.Series(y_true).max()), float(pd.Series(y_pred).max()))

    plt.figure(figsize=(5, 5))
    # Points closer to the diagonal have smaller absolute errors.
    plt.scatter(y_true, y_pred, alpha=0.65)
    plt.plot([min_value, max_value], [min_value, max_value], color="black", linestyle="--")
    plt.title(f"Dispersao real vs previsto - {modelo}{titulo_sufixo}")
    plt.xlabel(f"{eixo_label} real")
    plt.ylabel(f"{eixo_label} previsto")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=300)
    plt.close()


def salvar_graficos(
    datas: pd.Series,
    y_true: pd.Series,
    predicoes: dict[str, pd.Series],
    pasta_saida: str | Path,
    y_label: str = "GHI normalizado",
    titulo_sufixo: str = "",
) -> None:
    """Save the combined plot and individual figures for each model."""
    pasta_saida = Path(pasta_saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)

    # Save the comparison across all models first.
    gerar_grafico_temporal(
        datas,
        y_true,
        predicoes,
        pasta_saida / "serie_temporal_teste_real_modelos.png",
        y_label=y_label,
        titulo_sufixo=titulo_sufixo,
    )

    # Then export a separate set of figures for each model.
    for nome_modelo, y_pred in predicoes.items():
        nome_seguro = nome_modelo.lower()
        gerar_grafico_real_vs_previsto(
            datas,
            y_true,
            y_pred,
            nome_modelo,
            pasta_saida / f"{nome_seguro}_real_vs_previsto.png",
            y_label=y_label,
            titulo_sufixo=titulo_sufixo,
        )
        gerar_grafico_dispersao(
            y_true,
            y_pred,
            nome_modelo,
            pasta_saida / f"{nome_seguro}_dispersao_real_vs_previsto.png",
            eixo_label=y_label,
            titulo_sufixo=titulo_sufixo,
        )

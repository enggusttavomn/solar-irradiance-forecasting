"""Figure S1 ranks the five models by cumulative MAE at each of twelve horizons."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.figure import Figure

from analysis import HORIZONTES, MODELOS, Dados

from .style import CORES, TINTA, nomes

ESCALA = [CORES["TimesNet"], "#A2C8F6", "#F1F4F8", "#F5B68B", CORES["Transformer"]]


def classificar(dados: Dados) -> np.ndarray:
    """Rank models within each task and horizon using unrounded MAE for unquantized inputs."""
    colunas = []
    for tarefa, horizontes in HORIZONTES.items():
        for h in horizontes:
            valores = [dados.macro["sem_quantizacao", tarefa, h, m].mae for m in MODELOS]
            # Flag near ties so the model order cannot determine a rank.
            if np.any(np.diff(sorted(valores)) <= 1e-10):
                raise ValueError(f"Empate em {tarefa} no horizonte {h}. Confira as métricas.")
            colunas.append(np.argsort(np.argsort(valores)) + 1)
    return np.column_stack(colunas)


def desenhar(rank: np.ndarray, pt: bool) -> Figure:
    """Show one rank per model and horizon, with rank 1 denoting the lowest MAE."""
    fig, ax = plt.subplots(figsize=(7.12, 2.18))
    fig.subplots_adjust(left=0.143, right=0.988, bottom=0.259, top=0.807)
    ax.imshow(rank, cmap=ListedColormap(ESCALA), norm=BoundaryNorm(np.arange(0.5, 6), 5), aspect="auto")
    for y, x in np.ndindex(rank.shape):
        n = int(rank[y, x])
        ax.text(
            x, y, str(n), color="white" if n in (1, 5) else TINTA, ha="center", va="center",
            fontweight="bold" if n == 1 else "normal", fontsize=9.7,
        )
    rotulos = nomes(pt)
    ax.set_yticks(range(len(MODELOS)), [rotulos.get(modelo, modelo) for modelo in MODELOS])
    # The two one-month columns belong to separate one-step and six-step tasks.
    meses = ["1 mês", "1 mês", "3 meses", "6 meses"] if pt else ["1 mo", "1 mo", "3 mo", "6 mo"]
    ax.set_xticks(range(12), ["24 h", "48 h", "72 h", "1 d", "3 d", "7 d", "14 d", "30 d"] + meses)
    ax.tick_params(axis="both", length=0, labelsize=8.4, pad=4, labelcolor=TINTA)
    ax.spines[:].set_visible(False)
    for x in (2.5, 7.5, 8.5):
        ax.axvline(x, lw=2.6, color="white")
    grupos = (
        ["Horária", "Diária", "Mensal\n1 passo", "Mensal · 6 passos"] if pt
        else ["Hourly", "Daily", "Monthly\n1 step", "Monthly · 6 steps"]
    )
    for pos, label in zip([1, 5, 8, 10], grupos, strict=True):
        ax.text(
            pos, -0.77, label, ha="center", va="bottom", color=TINTA, fontweight="bold",
            fontsize=8.8, linespacing=0.92,
        )
    ax.set_xlabel(
        "Horizonte cumulativo em cada tarefa" if pt else "Cumulative forecast horizon within each task",
        fontsize=9, labelpad=6, color=TINTA,
    )
    return fig

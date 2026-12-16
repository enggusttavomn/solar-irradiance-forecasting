"""Figure 7 pairs a week of hourly GHI at Hyundai Metaplant Georgia with annual test MAE."""

import csv
import math
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator

from analysis import MODELOS, Dados

from .style import CORES, TINTA, nomes, numero

SITE = "Hyundai Metaplant Georgia"
START = datetime(2024, 8, 2)
EVENT = datetime(2024, 8, 5)


def ler_semana(caminho: Path) -> list[tuple[float, ...]]:
    """Check 168 hourly targets against the forecasts issued at each day's local midnight."""
    with caminho.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 7 * 24:
        raise ValueError("A semana deve conter 168 alvos horários.")
    columns = ("ghi_real_wm2", "previsao_pos_persistencia_wm2", "previsao_pos_sazonal_ingenuo_wm2")
    values = []
    for index, row in enumerate(rows):
        target = START + timedelta(hours=index)
        if not (
            row["localidade"] == SITE
            and datetime.fromisoformat(row["timestamp_alvo_local_fixo"]) == target
            and datetime.fromisoformat(row["origem_local_fixa"]) == target.replace(hour=0)
            and int(row["passo_h"]) == target.hour + 1
        ):
            raise ValueError(f"Localidade, alvo, origem ou passo inesperado na linha {index + 1}.")
        point = tuple(float(row[column]) for column in columns)
        if not all(math.isfinite(value) and 0 <= value <= 1000 for value in point):
            raise ValueError(f"Irradiância fora da escala da Figura 7 em {target}.")
        values.append(point)
    return values


def desenhar(dados: Dados, week: list[tuple[float, ...]], pt: bool) -> Figure:
    """Plot the weekly GHI series alongside the two deterministic forecasts."""
    # Annual scores cover all hourly lead times through hour 72 at this site.
    # These averages cannot reconstruct neural forecasts for the selected week.
    scores = [
        (modelo, dados.locais["sem_quantizacao", "hourly_72_extension", 72, modelo, SITE].mae)
        for modelo in MODELOS
    ]
    scores.sort(key=lambda record: record[1])
    if scores[-1][1] > 89:
        raise ValueError("MAE fora da escala da Figura 7.")
    fig = plt.figure(figsize=(7.05, 3.58))
    axes = [fig.add_axes(rect) for rect in [(0.084, 0.542, 0.900, 0.317), (0.084, 0.121, 0.900, 0.227)]]
    hourly, annual = axes
    for ax in axes:
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("0.55")
            ax.spines[side].set_linewidth(0.5)
        ax.tick_params(length=0, pad=3)
        ax.grid(axis="y", color="#DDE1E3", linewidth=0.5)
        ax.set_axisbelow(True)
    fig.text(0.014, 0.958, "(a)", fontweight="bold")
    fig.text(0.072, 0.958, "Perfis horários de GHI" if pt else "Hourly GHI profiles", fontweight="bold")
    fig.text(0.014, 0.400, "(b)", fontweight="bold")
    fig.text(0.072, 0.400, "MAE local de 1 a 72 h nas 363 origens de 2024" if pt
             else "Local MAE over hours 1–72 across all 363 forecast origins in 2024", fontweight="bold")
    labels = ["GHI de referência", "Persistência", "Sazonal ingênuo"] if pt else [
        "Reference GHI", "Persistence", "Seasonal naïve"]
    styles = [dict(color=TINTA, linewidth=1.45, zorder=4),
              dict(color=CORES["Persistencia"], linewidth=1.1, linestyle=(0, (4, 2)), zorder=3),
              dict(color=CORES["Sazonal ingenuo"], linewidth=1.1, linestyle=(0, (0.8, 2)),
                   dash_capstyle="round", zorder=2)]
    event_day = (EVENT - START).days
    hourly.axvspan(24 * event_day, 24 * (event_day + 1), color="#E7ECEF", linewidth=0, zorder=0)
    for day in range(7):
        if day:
            hourly.axvline(24 * day, color="0.78", linewidth=0.5, zorder=1)
        # Center hourly means and start a new curve at each daily forecast origin.
        positions = [day * 24 + hour + 0.5 for hour in range(24)]
        day_values = week[day * 24:(day + 1) * 24]
        for series, style in enumerate(styles):
            hourly.plot(positions, [point[series] for point in day_values],
                        label=labels[series] if day == 0 else "_nolegend_", **style)
    hourly.legend(loc="lower left", bbox_to_anchor=(0.0, 1.006), borderaxespad=0, ncol=3,
                  handlelength=2.7, handletextpad=0.5, columnspacing=1.4, frameon=False, fontsize=8.1)
    hourly.set(xlim=(0, 168), ylim=(-21, 1000), ylabel="GHI (W/m²)")
    hourly.yaxis.set_major_locator(MultipleLocator(250))
    days = [START + timedelta(days=i) for i in range(7)]
    hourly.set_xticks([i * 24 + 12 for i in range(7)],
                      [f"{day.day} ago." if pt else f"Aug {day.day}" for day in days])
    hourly.get_xticklabels()[event_day].set_fontweight("bold")
    annual.set(ylabel="MAE (W/m²)", ylim=(0, 89), xlim=(-0.5, len(scores) - 0.5))
    annual.yaxis.set_major_locator(MultipleLocator(20))
    model_names = nomes(pt)
    for index, (model, score) in enumerate(scores):
        highlighted = model == "TimesNet"
        annual.bar(index, score, width=0.45, color=CORES[model],
                   edgecolor=CORES[model], linewidth=0.55, zorder=2)
        number = numero(score, pt)
        annual.annotate(number, (index, score), xytext=(0, 2), textcoords="offset points", ha="center",
                        va="bottom", fontsize=8.5, fontweight="bold" if highlighted else "normal")
    annual.set_xticks(range(len(scores)), [model_names.get(model, model) for model, _ in scores])
    for tick, (model, _) in zip(annual.get_xticklabels(), scores):
        if model == "TimesNet":
            tick.set_fontweight("bold")
    return fig

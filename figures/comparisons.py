"""Figures 4–6 compare cumulative errors, site differences and sensitivity to quantization."""

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.figure import Figure

from analysis import HORIZONTES, LOCALIDADES, MODELOS, VARIANTES, Dados

from .style import CORES, MARCADORES, TRACOS, nomes, numero

CONTROLE = "sem_quantizacao"
CURTOS = {"hourly_72_extension": "72 h", "daily_30": "30 d", "monthly_1": "1 mo", "monthly_6": "6 mo"}
CURTOS_PT = {**CURTOS, "monthly_1": "1 mês", "monthly_6": "6 meses"}


def horizontes(dados: Dados, pt: bool) -> Figure:
    """Plot cumulative MAE for unquantized inputs and label the final errors in Figure 4."""

    names = nomes(pt)
    titles = (
        ("Horária · 72 h", "Diária · 30 dias", "Mensal · 1 mês", "Mensal · 6 meses") if pt
        else ("Hourly · 72 h", "Daily · 30 days", "Monthly · 1 month", "Monthly · 6 months")
    )
    units = ("horas", "dias", "", "meses") if pt else ("hours", "days", "", "months")
    xlabel = "Horizonte cumulativo" if pt else "Cumulative horizon"
    mae = "MAE macro (W/m²)" if pt else "Macro-MAE (W/m²)"

    def series(ax, task, model, x, y, winner, line=True):
        focal = winner == model
        ax.plot(x, y, color=CORES[model], ls=TRACOS[model] if line else "none",
                lw=1.55 if focal else 1.1, marker=MARCADORES[model], ms=4.1,
                markerfacecolor=CORES[model] if model == "TimesNet" else "white",
                markeredgewidth=0.9, zorder=4 if focal else 3, gid=f"{task}/{model}")

    def curves(ax, task, models, limits, ticks, winner):
        horizons = HORIZONTES[task]
        ax.set_xlim(horizons[0] - 0.04 * (horizons[-1] - horizons[0]), horizons[-1])
        ax.set_ylim(*limits)
        ax.set_xticks(horizons)
        ax.set_yticks(ticks)
        ax.grid(False)
        ax.grid(axis="y", color="0.86", alpha=1, lw=0.5)
        ax.spines[["right", "top"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("0.5")
        ax.tick_params(length=2.2, width=0.6, labelsize=8, pad=2)
        scores = {}
        for model in models:
            values = [dados.macro[CONTROLE, task, h, model].mae for h in horizons]
            if min(values) < limits[0] or max(values) > limits[1]:
                raise ValueError(f"Revise a escala da Figura 4 para {task}, {model}.")
            series(ax, task, model, horizons, values, winner)
            ax.lines[-1].set_clip_on(False)
            scores[model] = values[-1]

        # Keep terminal labels at least 11 points apart even when the errors nearly coincide.
        ordered = sorted(models, key=scores.get)
        axis_height = ax.get_position().height * ax.figure.get_figheight() * 72
        gap = 11 / axis_height * (limits[1] - limits[0])
        positions = []
        for model in ordered:
            positions.append(max(scores[model], positions[-1] + gap if positions else limits[0] + gap / 2))
        positions[-1] = min(positions[-1], limits[1] - gap / 2)
        for i in range(len(positions) - 2, -1, -1):
            positions[i] = min(positions[i], positions[i + 1] - gap)
        for model, ypos in zip(ordered, positions):
            transform = ax.get_yaxis_transform()
            ax.plot([1.021, 1.106], [scores[model], ypos], transform=transform,
                    color="0.55", lw=0.65, clip_on=False)
            style = dict(transform=transform, va="center", fontsize=8,
                         fontweight="bold" if model == winner else "normal")
            ax.text(1.126, ypos, names.get(model, model), color=CORES[model], **style)
            ax.text(1.80, ypos, numero(scores[model], pt), ha="right", **style)

    fig = plt.figure(figsize=(7.15, 4.75))
    grid = fig.add_gridspec(2, 2, left=0.088, right=0.99, bottom=0.10, top=0.94, wspace=0.26, hspace=0.60)
    for i, task in enumerate(HORIZONTES):
        panel = grid[i // 2, i % 2]
        last = HORIZONTES[task][-1]
        ordered = sorted(MODELOS, key=lambda model: dados.macro[CONTROLE, task, last, model].mae)
        winner = ordered[0]
        if task == "monthly_1":
            # The one-month task has a single horizon and its own training run.
            ax = fig.add_subplot(panel)
            for row, model in enumerate(ordered):
                value = dados.macro[CONTROLE, task, last, model].mae
                if value > 36:
                    raise ValueError(f"Revise a escala da Figura 4 para {task}, {model}.")
                style = dict(va="center", fontsize=8, fontweight="bold" if model == winner else "normal")
                ax.text(-21, row, names.get(model, model), color=CORES[model], **style)
                ax.hlines(row, 0, value, color="0.78", lw=0.7)
                series(ax, task, model, [value], [row], winner, line=False)
                ax.annotate(
                    numero(value, pt), (value, row), xytext=(5, 0), textcoords="offset points", **style,
                )
            ax.set_ylim(len(ordered) - 0.5, -0.5)
            ax.set_xlim(-21, 43)
            ax.set_xticks([0, 10, 20, 30])
            ax.set_yticks([])
            ax.spines[["top", "left", "right"]].set_visible(False)
            ax.spines["bottom"].set_bounds(0, 36)
            ax.spines["bottom"].set_color("0.5")
            ax.tick_params(length=2.2, width=0.6, labelsize=8, pad=2)
            ax.grid(False)
            ax.set_xlabel(mae, fontsize=8.5)
            header = ax
        else:
            plot_slot = panel.subgridspec(1, 2, width_ratios=[1, 0.82], wspace=0)[0, 0]
            if task == "monthly_6":
                # A broken axis keeps the larger persistence errors visible.
                split = plot_slot.subgridspec(2, 1, height_ratios=(0.32, 0.68), hspace=0.12)
                upper, ax = (fig.add_subplot(split[j, 0]) for j in (0, 1))
                curves(upper, task, ("Persistencia",), (25, 100), [40, 80], winner)
                curves(ax, task, [m for m in MODELOS if m != "Persistencia"], (13, 19), [14, 16, 18], winner)
                upper.spines["bottom"].set_visible(False)
                upper.tick_params(axis="x", which="both", bottom=False, labelbottom=False)
                for part, y in ((upper, 0), (ax, 1)):
                    part.plot(0, y, marker=[(-1, -0.5), (1, 0.5)], markersize=6,
                              color="0.25", markeredgewidth=0.75, transform=part.transAxes, clip_on=False)
                header = upper
            else:
                ax = fig.add_subplot(plot_slot)
                if task == "hourly_72_extension":
                    limits, ticks = (43, 69), [45, 50, 55, 60, 65]
                else:
                    limits, ticks = (38, 64), [40, 45, 50, 55, 60]
                curves(ax, task, MODELOS, limits, ticks, winner)
                header = ax
            ax.set_ylabel(mae, fontsize=8.5, labelpad=3)
            ax.set_xlabel(f"{xlabel} ({units[i]})", fontsize=8.5)
        header.set_title(f"({chr(97 + i)})  {titles[i]}", loc="left", fontsize=10.5, pad=5)
    return fig


def _rotulo_local(nome: str) -> str:
    """Shorten site names for display while retaining the identifiers used in the CSVs."""
    abreviacoes = {
        "Ford Rouge Electric Vehicle Center": "Ford Rouge",
        "Hyundai Metaplant Georgia": "Hyundai Georgia",
        "Tesla Gigafactory": "Tesla",
        "Lucid AMP 1 Casa Grande": "Lucid Casa Grande",
        "Potosi": "Potosí",
        "Camacari": "Camaçari",
    }
    for original, curto in abreviacoes.items():
        nome = nome.replace(original, curto)
    return nome


def localidades(dados: Dados, pt: bool) -> Figure:
    """Use one deterministic baseline across all ten sites for each task in Figure 5.

    Choose the baseline with the lower mean MAE across sites. A positive
    difference means TimesNet has the lower MAE at that particular site.
    """
    names = nomes(pt)
    sites = LOCALIDADES
    references = ("Persistencia", "Sazonal ingenuo")
    columns, gains = [], []
    for task in HORIZONTES:
        last = HORIZONTES[task][-1]
        baseline = min(references, key=lambda m: dados.macro[CONTROLE, task, last, m].mae)
        horizon_label = (CURTOS_PT if pt else CURTOS)[task]
        columns.append(horizon_label + "\n" + names.get(baseline, baseline))
        gains.append([
            dados.locais[CONTROLE, task, last, baseline, site].mae
            - dados.locais[CONTROLE, task, last, "TimesNet", site].mae
            for site in sites
        ])
    gain = np.array(gains).T
    limit = max(20, float(np.abs(gain).max()))
    bounds = [-limit, -15, -10, -5, -1, 1, 5, 10, 15, limit]
    palette = ListedColormap([CORES["Transformer"], "#DD7940", "#F5B68B", "#FDE0C6",
                              "#F8F9FB", "#DCEBFF", "#A2C8F6", "#568EDA", CORES["TimesNet"]])
    norm = BoundaryNorm(bounds, palette.N, clip=True)
    fig, ax = plt.subplots(figsize=(7.1, 3.5))
    ax.grid(False)
    img = ax.pcolormesh(np.arange(len(HORIZONTES) + 1) - 0.5, np.arange(len(sites) + 1) - 0.5,
                        gain, cmap=palette, norm=norm, edgecolors="face", linewidth=0.25)
    ax.invert_yaxis()
    shortsites = [_rotulo_local(site) for site in sites]
    ax.set_yticks(range(len(sites)), shortsites)
    ax.set_xticks(range(len(HORIZONTES)), columns)
    ax.set_xlabel("Horizonte e referência determinística" if pt else "Horizon and deterministic baseline")
    for y in range(len(sites)):
        for x in range(len(HORIZONTES)):
            rgb = np.array(img.cmap(img.norm(gain[y, x]))[:3])
            # Use relative luminance to choose legible text on each background color.
            linear_rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
            luminance = linear_rgb @ np.array([0.2126, 0.7152, 0.0722])
            signed = ("+" if gain[y, x] >= 0 else "−") + numero(abs(gain[y, x]), pt)
            ax.text(x, y, signed, ha="center", va="center", fontsize=8,
                    color="white" if luminance < 0.179 else "black")
    label = "MAE da referência − MAE da TimesNet" if pt else "Baseline MAE − TimesNet MAE"
    tick_limit = 5 * math.floor(limit / 5)
    ticks = range(-tick_limit, tick_limit + 1, 5)
    fig.colorbar(img, ax=ax, pad=0.03, spacing="proportional", ticks=ticks, label=label + r" (W/m$^2$)")
    fig.tight_layout()
    return fig


def margens(dados: Dados, pt: bool) -> Figure:
    """In Figure 6, subtract TimesNet MAE from the lowest MAE among its four competitors."""

    conditions = ("Sem quantização", "64 níveis", "128 níveis", "256 níveis") if pt else (
        "Unquantized", "64 levels", "128 levels", "256 levels")
    tasks = ("72 h", "30 dias", "1 mês", "6 meses") if pt else ("72 h", "30 d", "1 mo", "6 mo")
    margins, leaders = [], []
    for variant in VARIANTES:
        column, names = [], []
        for task in HORIZONTES:
            horizon = HORIZONTES[task][-1]
            errors = {model: dados.macro[variant, task, horizon, model].mae for model in MODELOS}
            focal_error = errors.pop("TimesNet")
            rival = min(errors, key=errors.get)
            delta = errors[rival] - focal_error
            column.append(delta)
            names.append("TimesNet" if delta > 0 else rival if delta < 0 else "=")
        margins.append(column)
        leaders.append(names)

    # Shared axis limits make all 16 margins comparable across the four panels.
    smallest = min(min(column) for column in margins)
    largest = max(max(column) for column in margins)
    span = max(largest - smallest, 1)
    limits = (min(0, smallest) - 0.31 * span, max(0, largest) + 0.37 * span)
    fig, axes = plt.subplots(1, 4, figsize=(7.05, 2.0), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.157, right=0.995, top=0.84, bottom=0.25, wspace=0.09)
    for ax, condition, values in zip(axes, conditions, margins, strict=True):
        ax.set_title(condition, fontsize=9.8, pad=7, fontweight="bold")
        ax.grid(False)
        ax.set_xlim(*limits)
        ax.set_ylim(3.5, -0.5)
        ax.axvline(0, color="0.42", linewidth=0.9)
        for row, value in enumerate(values):
            color = CORES["TimesNet"] if value >= 0 else CORES["Transformer"]
            ax.hlines(row, 0, value, color=color, linewidth=2)
            ax.plot(value, row, "o" if value >= 0 else "D",
                    color=color, markersize=4.2)
            label = numero(abs(value), pt)
            sign = "+" if value >= 0 else "−"
            ax.annotate(sign + label, (value, row), xytext=(3 if value >= 0 else -3, 0),
                        textcoords="offset points", ha="left" if value >= 0 else "right",
                        va="center", fontsize=8.0)
        ax.set_xticks([0, 2, 4, 6])
        ax.tick_params(axis="x", labelsize=8, length=2, colors="0.30")
        ax.tick_params(axis="y", length=0, pad=12, labelsize=8.3)
        for side in ("top", "left", "right"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color("0.7")
    ylabels = []
    for row, task_name in enumerate(tasks):
        winners = {column[row] for column in leaders}
        ylabels.append(task_name + "  ·  " + winners.pop() if len(winners) == 1 else task_name)
    axes[0].set_yticks(range(len(tasks)), ylabels)
    unit = "MAE do melhor concorrente − MAE da TimesNet" if pt else "Lowest competing MAE − TimesNet MAE"
    fig.text(0.57, 0.025, unit + " (W/m²)", ha="center", fontsize=9.5)
    return fig

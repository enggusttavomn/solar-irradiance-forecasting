"""Draw Figure 7 from the published TimesNet curve and audited baseline series."""

import csv
import math
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator

from .style import CORES, TINTA, nomes

SITE = "Hyundai Metaplant Georgia"
START = datetime(2024, 8, 2)
EVENT = datetime(2024, 8, 5)


def ler_semana(baselines: Path, timesnet: Path) -> list[tuple[float, ...]]:
    """Match each point to the local hour and its lead from that day's forecast origin."""
    with baselines.open(encoding="utf-8-sig", newline="") as stream:
        reference = list(csv.DictReader(stream))
    with timesnet.open(encoding="utf-8-sig", newline="") as stream:
        curve = list(csv.DictReader(stream))
    if len(reference) != 7 * 24 or len(curve) != len(reference):
        raise ValueError("Figure 7 requires 168 hourly targets for every series.")

    values = []
    for index, (row, forecast) in enumerate(zip(reference, curve, strict=True)):
        target = START + timedelta(hours=index)
        if not (
            row["localidade"] == SITE
            and datetime.fromisoformat(row["timestamp_alvo_local_fixo"]) == target
            and datetime.fromisoformat(forecast["timestamp_alvo_local_fixo_utc_menos_05"]) == target
            and datetime.fromisoformat(row["origem_local_fixa"]) == target.replace(hour=0)
            and int(row["passo_h"]) == target.hour + 1
        ):
            raise ValueError(f"Unexpected site, target, origin or lead in Figure 7 at {target}.")
        point = (
            float(row["ghi_real_wm2"]),
            float(forecast["ghi_wm2_derivada_do_pdf"]),
            float(row["previsao_pos_persistencia_wm2"]),
            float(row["previsao_pos_sazonal_ingenuo_wm2"]),
        )
        if not all(math.isfinite(value) and 0 <= value <= 1000 for value in point):
            raise ValueError(f"Irradiance exceeds the Figure 7 scale at {target}.")
        if row["mascara_noturna"] == "True" and point[1] != 0:
            raise ValueError(f"Nonzero TimesNet forecast during the night at {target}.")
        values.append(point)
    return values


def desenhar(week: list[tuple[float, ...]], pt: bool) -> Figure:
    """Plot the hourly reference and three forecast series in either language."""
    fig = plt.figure(figsize=(7.05, 2.50))
    hourly = fig.add_axes((0.084, 0.130, 0.900, 0.720))
    for side in ("top", "right"):
        hourly.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        hourly.spines[side].set_color("0.55")
        hourly.spines[side].set_linewidth(0.5)
    hourly.tick_params(length=0, pad=3)
    hourly.grid(axis="y", color="#DDE1E3", linewidth=0.5)
    hourly.set_axisbelow(True)
    names = nomes(pt)
    labels = [
        "GHI de referência" if pt else "Reference GHI",
        "TimesNet",
        names["Persistencia"],
        names["Sazonal ingenuo"],
    ]
    styles = [
        dict(color=TINTA, linewidth=1.45, zorder=4),
        dict(color=CORES["TimesNet"], linewidth=1.2, marker="o", markersize=2.6,
             markeredgewidth=0.55, markerfacecolor="white", markevery=[7, 10, 13, 16, 19],
             zorder=5),
        dict(color=CORES["Persistencia"], linewidth=1.0, linestyle=(0, (4, 2)), zorder=3),
        dict(color=CORES["Sazonal ingenuo"], linewidth=1.1, linestyle=(0, (0.8, 2)),
             dash_capstyle="round", zorder=2),
    ]
    event_day = (EVENT - START).days
    hourly.axvspan(24 * event_day, 24 * (event_day + 1), color="#E7ECEF", linewidth=0, zorder=0)
    for day in range(7):
        if day:
            hourly.axvline(24 * day, color="0.78", linewidth=0.5, zorder=1)
        # Center each hourly mean and start each daily forecast on its own line.
        positions = [day * 24 + hour + 0.5 for hour in range(24)]
        day_values = week[day * 24:(day + 1) * 24]
        for series, style in enumerate(styles):
            hourly.plot(positions, [point[series] for point in day_values],
                        label=labels[series] if day == 0 else "_nolegend_", **style)
    hourly.legend(loc="lower center", bbox_to_anchor=(0.495, 1.024), borderaxespad=0,
                  ncol=len(styles), handlelength=2.45, handletextpad=0.5, columnspacing=1.6,
                  frameon=False, fontsize=8.5)
    hourly.set(xlim=(0, 168), ylim=(-21, 1000), ylabel="GHI (W/m²)")
    hourly.yaxis.set_major_locator(MultipleLocator(250))
    days = [START + timedelta(days=i) for i in range(7)]
    hourly.set_xticks([i * 24 + 12 for i in range(7)],
                      [f"{day.day} ago." if pt else f"Aug {day.day}" for day in days])
    hourly.get_xticklabels()[event_day].set_fontweight("bold")
    return fig

"""Figure 1 shows the climate classes at the ten sites with a close-up of Detroit."""

import csv
import hashlib
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.figure import Figure
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter
from PIL import Image

from .style import TINTA

CLASSES = {
    "Af": "#5BACC0", "BWh": "#DB835C", "BWk": "#DBA8AD", "BSh": "#EFC275",
    "Csb": "#9896C8", "Cfa": "#96C8AE", "Dfa": "#8AADE2",
}


def ler_mapa(dados: Path):
    """Read site classes sampled at 1 km and use the 0.5° grid only as a backdrop."""
    pasta = dados / "external/koppen_geiger/Beck_KG_V1"
    raster = pasta / "Beck_KG_V1_present_0p5.tif"
    legenda = pasta / "legend.txt"
    with (dados / "context/geographic_context.csv").open(encoding="utf-8-sig", newline="") as stream:
        registros = list(csv.DictReader(stream))
    if len(registros) != 10 or {r["classe_codigo"] for r in registros} != set(CLASSES):
        raise ValueError("Esperavam-se dez localidades representando sete classes climáticas.")
    if any(r["crs"] != "EPSG:4326" for r in registros):
        raise ValueError("As coordenadas devem estar em WGS84.")
    # The original inventory identifies the background raster by its MD5 checksum.
    digest = hashlib.md5(raster.read_bytes(), usedforsecurity=False).hexdigest()
    if any(r["md5_raster_fundo_05grau"] != digest for r in registros):
        raise ValueError("O raster de fundo difere do registrado no contexto geográfico.")
    pontos = {
        int(r["ordem"]): (float(r["longitude"]), float(r["latitude"]))
        for r in registros
    }
    if set(pontos) != set(range(1, 11)):
        raise ValueError("A numeração das localidades deve ir de 1 a 10.")
    with Image.open(raster) as imagem:
        classes = np.asarray(imagem).copy()
        if (
            classes.shape != (360, 720)
            or tuple(imagem.tag_v2[33550])[:2] != (0.5, 0.5)
            or tuple(imagem.tag_v2[33922]) != (0, 0, 0, -180, 90, 0)
        ):
            raise ValueError("Grade geográfica incompatível com a resolução de 0,5°.")
    pares = re.findall(r"(?m)^\s*(\d+):\s+(\w+)", legenda.read_text(encoding="utf-8-sig"))
    codigos = {int(k): v for k, v in pares}
    if set(codigos) != set(range(1, 31)) or any(
        codigos[int(r["classe_id"])] != r["classe_codigo"] for r in registros
    ):
        raise ValueError("A legenda de Köppen–Geiger difere das classes registradas.")
    return pontos, classes, codigos


def desenhar(geo, pt: bool) -> Figure:
    """Map the ten study sites and show the two nearby Detroit sites in a separate panel."""
    pontos, classes, codigos = geo
    outras = "#D9DFE4"
    cores = ListedColormap(["#F7FAFD"] + [CLASSES.get(codigos[i], outras) for i in range(1, 31)])
    fig = plt.figure(figsize=(7.14, 4.53))
    a = fig.add_axes((0.059, 0.178, 0.434, 0.732))
    b = fig.add_axes((0.569, 0.59, 0.406, 0.32))
    c = fig.add_axes((0.569, 0.178, 0.406, 0.275))

    def numero(z):
        texto = f"{abs(z):g}"
        return texto.replace(".", ",") if pt else texto

    def painel(ax, titulo, limites, xt, yt, fundo=True):
        if fundo:
            xlo, xhi, ylo, yhi = limites
            # The grid starts at the northwest corner and has two cells per degree.
            x0, x1 = round((xlo + 180) * 2), round((xhi + 180) * 2)
            y0, y1 = round((90 - yhi) * 2), round((90 - ylo) * 2)
            ax.imshow(
                classes[y0:y1, x0:x1], origin="upper", extent=limites, interpolation="nearest",
                cmap=cores, vmin=-0.5, vmax=30.5, aspect="auto", rasterized=True,
            )
        else:
            ax.set_facecolor("#F4F8FC")
            ax.grid(color="#CBD8E5", lw=0.45)
        ax.set_xlim(*limites[:2])
        ax.set_ylim(*limites[2:])
        ax.set_xticks(xt)
        ax.set_yticks(yt)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v) + ("°O" if pt else "°W")))
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda v, _: numero(v) + "°" + ("N" if v > 0 else "S" if v < 0 else ""))
        )
        ax.tick_params(labelsize=7.9, pad=3, length=2.4, color="#516882", labelcolor=TINTA)
        ax.set_title(titulo, loc="left", pad=5, fontweight="bold", fontsize=10.2, color=TINTA)
        for spine in ax.spines.values():
            spine.set(color="#748BA3", linewidth=0.5)

    painel(
        a, "(a)  Américas" if pt else "(a)  Americas", (-130, -30, -56, 55),
        [-120, -90, -60, -30], [40, 20, 0, -20, -40],
    )
    painel(
        b, "(b)  Estados Unidos" if pt else "(b)  United States", (-127, -67, 24, 50),
        [-120, -100, -80], [30, 40, 50],
    )
    painel(
        c, "(c)  Detroit", (-83.32, -82.90, 42.2, 42.5), [-83.3, -83.1, -82.9],
        [42.2, 42.3, 42.4, 42.5], fundo=False,
    )

    def marcar(ax, n, pos=(0, 0)):
        seta = None
        if pos != (0, 0):
            ax.plot(*pontos[n], "o", ms=3.7, mec="white", mew=0.6, mfc=TINTA, zorder=4)
            seta = dict(arrowstyle="-", lw=0.7, color=TINTA, shrinkA=0, shrinkB=0)
        ax.annotate(
            str(n), pontos[n], xytext=pos, textcoords="offset points", ha="center", va="center",
            fontsize=8.1, fontweight="bold", color="white", zorder=5,
            bbox=dict(boxstyle="circle,pad=.19", fc=TINTA, ec="white", lw=0.8),
            arrowprops=seta,
        )

    marcar(a, 1)
    marcar(a, 10, (1, -10))
    for i in range(2, 10):
        a.plot(*pontos[i], "o", mfc=TINTA, ms=3.7, mec="white", mew=0.55)
    a.add_patch(Rectangle((-127, 24), 60, 26, fill=False, ls=(0, (3, 2)), lw=0.75, color=TINTA))
    a.text(-65, 42, "(b)", ha="left", va="center", color=TINTA, fontweight="bold")
    for n, pos in [(2, (5, 7)), (6, (-5, -9)), (3, (0, 0)), (4, (0, 0)), (5, (0, 0)), (7, (0, 0))]:
        marcar(b, n, pos)
    for n in (8, 9):
        b.plot(*pontos[n], "o", mfc=TINTA, ms=3.1, mec="white", mew=0.5)
    b.add_patch(Rectangle((-84.3, 41.1), 2.6, 2.6, fill=False, lw=0.7, color=TINTA))
    b.annotate(
        "Detroit (c)", (-82.5, 43.4), xytext=(-76.5, 46), ha="center", va="center", fontsize=8.1,
        bbox=dict(boxstyle="round,pad=.15", fc="white", ec="none"),
        arrowprops=dict(arrowstyle="-", lw=0.7, color=TINTA),
    )
    marcar(c, 8)
    marcar(c, 9)
    c.annotate(
        "GM Factory Zero", pontos[8], xytext=(-10, 5), textcoords="offset points",
        ha="right", va="bottom", color=TINTA, fontsize=8.7,
    )
    c.annotate(
        "Ford Rouge EV Center", pontos[9], xytext=(9, -5), textcoords="offset points",
        ha="left", va="top", color=TINTA, fontsize=8.7,
    )
    handles = [Patch(facecolor=v, label=k) for k, v in CLASSES.items()]
    handles.append(Patch(facecolor=outras, label="Outras classes" if pt else "Other classes"))
    fig.legend(
        handles=handles, loc="lower center", ncols=8, frameon=False, fontsize=8.5,
        handlelength=1.4, columnspacing=1.35, handletextpad=0.4, bbox_to_anchor=(0.52, 0.003),
    )
    return fig

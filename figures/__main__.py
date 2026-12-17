"""Generate figures in build/figures while preserving both manuscript directories."""

import argparse
from pathlib import Path

from analysis import carregar

RAIZ = Path(__file__).resolve().parents[1]


def gerar(raiz: Path) -> None:
    """Render six PDFs per language from validated metrics and contextual data."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from . import comparisons as comparacoes, style as estilo, map as mapa, ranking, week as semana

    dados = carregar(raiz / "results")
    geo = mapa.ler_mapa(raiz / "data")
    context = raiz / "data/context"
    semana_ghi = semana.ler_semana(
        context / "baseline_time_series.csv",
        context / "hyundai_weekly_timesnet_from_figure.csv",
    )
    posicoes = ranking.classificar(dados)

    def salvar(fig, nome, **opcoes):
        """Omit the PDF creation timestamp and release each figure after export."""
        destino = pasta / (nome + ".pdf")
        meta = {"CreationDate": None, **opcoes.pop("metadata", {})}
        try:
            fig.savefig(destino, metadata=meta, **opcoes)
        finally:
            plt.close(fig)
        print(destino.relative_to(raiz))

    for idioma in ("pt", "en"):
        pt = idioma == "pt"
        pasta = raiz / "build/figures" / idioma
        pasta.mkdir(parents=True, exist_ok=True)
        with plt.rc_context(estilo.PADRAO):
            salvar(mapa.desenhar(geo, pt), "climate_map", dpi=320, bbox_inches="tight", pad_inches=0.047)
            salvar(
                ranking.desenhar(posicoes, pt), "five_model_ranking",
                bbox_inches="tight", pad_inches=0.06,
            )
        with plt.rc_context(estilo.COMPARACOES):
            for desenhar, nome, margem in [
                (comparacoes.horizontes, "five_model_horizons", 0.08),
                (comparacoes.localidades, "five_model_site_variation", 0.08),
                (comparacoes.margens, "five_model_quantization", 0.035),
            ]:
                salvar(
                    desenhar(dados, pt), nome,
                    bbox_inches="tight", pad_inches=margem,
                )
        with plt.rc_context(estilo.SEMANA):
            salvar(
                semana.desenhar(semana_ghi, pt), "hyundai_weekly_case",
                metadata={"Title": "Hyundai Metaplant Georgia", "ModDate": None},
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        gerar(RAIZ)
    except ModuleNotFoundError as exc:
        parser.error(f"{exc}. Instale as dependências com python -m pip install -r requirements/figures.txt")
    except (KeyError, ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

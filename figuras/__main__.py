"""Gera cópias dos gráficos em build/figuras sem alterar os manuscritos."""

import argparse
from pathlib import Path

from analise import carregar

RAIZ = Path(__file__).resolve().parents[1]


def gerar(raiz: Path) -> None:
    """Gera os doze PDFs a partir das métricas validadas e dos dados de contexto."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from . import comparacoes, estilo, mapa, ranking, semana

    dados = carregar(raiz / "resultados")
    geo = mapa.ler_mapa(raiz / "dados")
    semana_ghi = semana.ler_semana(raiz / "dados/contexto/contexto_temporal_baselines.csv")
    posicoes = ranking.classificar(dados)

    def salvar(fig, nome, **opcoes):
        destino = pasta / (nome + ".pdf")
        meta = {"CreationDate": None, **opcoes.pop("metadata", {})}
        try:
            fig.savefig(destino, metadata=meta, **opcoes)
        finally:
            plt.close(fig)
        print(destino.relative_to(raiz))

    for idioma in ("pt", "en"):
        pt = idioma == "pt"
        pasta = raiz / "build/figuras" / idioma
        pasta.mkdir(parents=True, exist_ok=True)
        with plt.rc_context(estilo.PADRAO):
            salvar(mapa.desenhar(geo, pt), "mapa_climatico", dpi=320, bbox_inches="tight", pad_inches=0.047)
            salvar(
                ranking.desenhar(posicoes, pt), "ranking_cinco_modelos",
                bbox_inches="tight", pad_inches=0.06,
            )
        with plt.rc_context(estilo.COMPARACOES):
            for desenhar, nome, margem in [
                (comparacoes.horizontes, "horizontes", 0.08),
                (comparacoes.localidades, "heterogeneidade", 0.08),
                (comparacoes.margens, "quantizacao", 0.035),
            ]:
                salvar(
                    desenhar(dados, pt), f"{nome}_cinco_modelos",
                    bbox_inches="tight", pad_inches=margem,
                )
        with plt.rc_context(estilo.SEMANA):
            salvar(
                semana.desenhar(dados, semana_ghi, pt), "caso_semanal_hyundai",
                metadata={"Title": "Hyundai Metaplant Georgia", "ModDate": None},
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        gerar(RAIZ)
    except ModuleNotFoundError as exc:
        parser.error(f"{exc}. Instale as dependências com python -m pip install -r requirements/figuras.txt")
    except (KeyError, ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

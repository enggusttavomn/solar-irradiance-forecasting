"""Regression tests for the historical meeting notes and their update boundaries."""

import pandas as pd
import pytest

pytest.importorskip("torch")
from codigo_fonte.publicacoes import gerar_tabelas_baselines_adicionais as gerador


def test_english_results_match_the_archived_metrics_and_notes():
    """Compare the complete section with the checked-in data without writing anything."""
    macro = pd.read_csv(gerador.SAIDA / "consolidado/metricas_macro.csv")
    original = macro.copy(deep=True)
    base = gerador.estimativas_principais(macro)
    nota = gerador.nota_reuniao(base=base, macro=macro)

    assert "| Seasonal naïve | 65.90 | 58.78 | 16.94 | 18.00 |" in nota
    assert "| Climatology | Not evaluated | 45.51 | 12.57 | 13.03 |" in nota
    assert "| `hourly_72_extension` | XGBoost | 50.5025 |" in nota
    assert "| `daily_30` | DilatedRNN | 43.8520 |" in nota
    assert "| `monthly_1` | Climatology | 12.5747 |" in nota
    assert "| `monthly_6` | Climatology | 13.0272 |" in nota
    pd.testing.assert_frame_equal(macro, original)

    arquivo = gerador.RAIZ / "documentacao/REVISAO_BIBLIOGRAFICA_REUNIAO_ORIENTADOR.md"
    texto = arquivo.read_bytes().decode("utf-8")
    assert gerador.substituir_secao_reuniao(texto, nota) == texto


def test_ranking_uses_unrounded_terminal_errors():
    rows = [
        {"modelo": name, "tarefa": slug, "horizonte": horizon, "MAE_wm2": value}
        for slug in gerador.SLUGS
        for horizon, name, value in (
            (gerador.TAREFAS[slug].pred_len, "Persistencia", 5.0044),
            (gerador.TAREFAS[slug].pred_len, "Sazonal ingenuo", 5.0033),
            (0, "Climatologia", 0.01),
        )
    ]
    base = pd.DataFrame(rows)
    nota = gerador.nota_reuniao(base, base)

    assert "| Persistence | 5.00 | 5.00 | 5.00 | 5.00 |" in nota
    assert "| Seasonal naïve | 5.00 | 5.00 | 5.00 | 5.00 |" in nota
    for slug in gerador.SLUGS:
        assert f"| `{slug}` | Seasonal naïve | 5.0033 |" in nota


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_only_the_marked_section_changes(newline):
    prefix = f"# Notes  \n\n## 8. Sources\n\n{gerador.MARCADOR_REUNIAO}\n\n"
    old = "## 9. Resultados da extensão experimental\n\n### Old table\nOld data\n"
    suffix = "\n## 10. Appendix\n\nPreserve this paragraph.  \n"
    note = gerador.TITULO_REUNIAO + "\n\n### New table\nNew data\n"
    text = (prefix + old + suffix).replace("\n", newline)
    expected = (prefix + note + suffix).replace("\n", newline)

    assert gerador.substituir_secao_reuniao(text, note) == expected
    assert gerador.substituir_secao_reuniao(expected, note) == expected


@pytest.mark.parametrize("text", [
    "# Notes\n",
    gerador.MARCADOR_REUNIAO + "\n## 8. References\n",
    (gerador.MARCADOR_REUNIAO + "\n" + gerador.TITULO_REUNIAO + "\n") * 2,
])
def test_ambiguous_or_missing_section_is_rejected(text):
    with pytest.raises(ValueError):
        gerador.substituir_secao_reuniao(text, "Replacement\n")

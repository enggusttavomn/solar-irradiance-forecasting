"""Tabelas LaTeX/Markdown derivadas apenas da consolidacao verificada.

Nao treina, nao altera figuras, nao escolhe modelos pela conveniencia do resultado.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from codigo_fonte.experimentos import experimento_multirresolucao as m
from codigo_fonte.experimentos.experimento_baselines_adicionais import SAIDA, RAIZ, TAREFAS
from codigo_fonte.analises_e_relatorios.consolidar_baselines_adicionais import METRICAS

ORDEM = ["Persistencia", "Sazonal ingenuo", "Climatologia", "ARIMA", "XGBoost", "GRU", "LSTM", "Transformer", "Informer", "DilatedRNN", "TimesNet"]
NOMES = {"Persistencia": "Persistence", "Sazonal ingenuo": r"Seasonal na\"ive", "Climatologia": "Climatology"}
TITULOS = {"hourly_72_extension": "Hourly", "daily_30": "Daily", "monthly_1": "Monthly, one step", "monthly_6": "Monthly, six steps"}
SLUGS = ("hourly_72_extension", "daily_30", "monthly_1", "monthly_6")


def estimativas_principais(macro):
    return macro.loc[(macro.particao == "teste_2024") & (macro.tipo_horizonte == "cumulativo") & (
        (macro.tipo_estimativa == "deterministica") | (macro.tipo_estimativa == "ensemble") |
        ((macro.tarefa == "hourly_72_extension") & (macro.tipo_estimativa == "semente")))].copy()


def formatar(valor, serie, metrica):
    if not np.isfinite(valor):
        return "--"
    if metrica == "nRMSE":
        texto = f"{100 * valor:.2f}"
    elif metrica == "R2":
        texto = f"{valor:.3f}"
    else:
        texto = f"{valor:.2f}"
    unicos = np.unique(np.asarray(serie)[np.isfinite(serie)])
    if metrica == "R2":
        unicos = unicos[::-1]
    if len(unicos) and np.isclose(valor, unicos[0], atol=1e-10, rtol=0):
        return r"\textbf{" + texto + "}"
    if len(unicos) > 1 and np.isclose(valor, unicos[1], atol=1e-10, rtol=0):
        return r"\underline{" + texto + "}"
    return texto


def tabela_mae(base):
    terminal = {s: base.loc[(base.tarefa == s) & (base.horizonte == TAREFAS[s].pred_len)].set_index("modelo") for s in SLUGS}
    linhas = [r"\begin{table}[!htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
        r"\caption{Complete terminal-horizon cumulative macro-MAE (W/m$^2$). Bold and underline mark the best and second-best unrounded values within each task. Hourly results use seed 42; other learned-model results use five-seed ensembles.}",
        r"\label{tab:benchmark_adicional_mae}", r"\begin{tabular}{@{}lrrrr@{}}", r"\toprule", r"Model & 72 h & 30 d & 1 mo & 6 mo \\", r"\midrule"]
    for modelo in ORDEM:
        celulas = []
        for s in SLUGS:
            g = terminal[s]
            celulas.append(formatar(g.loc[modelo, "MAE_wm2"], g.MAE_wm2.to_numpy(), "MAE_wm2") if modelo in g.index else "--")
        linhas.append(NOMES.get(modelo, modelo) + " & " + " & ".join(celulas) + r" \\")
    return "\n".join(linhas + [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])


def tabelas_completas(base):
    linhas = []
    for s in SLUGS:
        for h in TAREFAS[s].horizontes:
            g = base.loc[(base.tarefa == s) & (base.horizonte == h)].set_index("modelo")
            unidade = {"horaria": "h", "diaria": "d", "mensal": "mo"}[TAREFAS[s].resolucao]
            linhas += [r"\begin{table}[!htbp]", r"\centering", r"\small", r"\setlength{\tabcolsep}{6pt}",
                "\\caption{" + TITULOS[s] + f": cumulative scores through {h} {unidade}. " +
                r"MAE and RMSE are in W/m$^2$, MSE in (W/m$^2$)$^2$, nRMSE in percent, and $R^2$ is dimensionless. Bold/underline indicate best/second-best values before rounding.}",
                r"\label{tab:baseline_" + s + "_" + str(h) + "}",
                r"\begin{tabular}{@{}lrrrrr@{}}", r"\toprule", r"Model & MAE & MSE & RMSE & nRMSE (\%) & $R^2$ \\", r"\midrule"]
            for modelo in ORDEM:
                if modelo in g.index:
                    celulas = [formatar(g.loc[modelo, met], g[met].to_numpy(), met) for met in METRICAS]
                    linhas.append(NOMES.get(modelo, modelo) + " & " + " & ".join(celulas) + r" \\")
            linhas += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(linhas)


def tabela_sementes(macro):
    base = macro.loc[(macro.particao == "teste_2024") & (macro.tipo_horizonte == "cumulativo") & (macro.tipo_estimativa == "semente")]
    linhas = [r"\begin{table}[!htbp]", r"\centering", r"\small", r"\setlength{\tabcolsep}{5pt}",
        r"\caption{Terminal cumulative macro-MAE across individual seeds: mean $\pm$ sample standard deviation (W/m$^2$). These are seed-level errors, not the error of the ensemble forecast. Hourly runs have one seed and no standard deviation.}",
        r"\label{tab:baseline_seeds}", r"\begin{tabular}{@{}lrrrr@{}}", r"\toprule", r"Model & 72 h ($N=1$) & 30 d ($N=5$) & 1 mo ($N=5$) & 6 mo ($N=5$) \\", r"\midrule"]
    for modelo in ORDEM:
        if modelo not in base.modelo.unique():
            continue
        celulas = []
        for s in SLUGS:
            valores = base.loc[(base.modelo == modelo) & (base.tarefa == s) & (base.horizonte == TAREFAS[s].pred_len), "MAE_wm2"]
            celulas.append(f"{valores.mean():.2f}" if len(valores) == 1 else "$" + f"{valores.mean():.2f}" + r"\pm" + f"{valores.std(ddof=1):.2f}" + "$")
        linhas.append(NOMES.get(modelo, modelo) + " & " + " & ".join(celulas) + r" \\")
    return "\n".join(linhas + [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])


MARCADOR_REUNIAO = "<!-- RESULTADOS_ADICIONAIS_INICIO -->"
TITULO_REUNIAO = "## 9. Results of the experimental extension"
NOMES_MARKDOWN = {**NOMES, "Sazonal ingenuo": "Seasonal naïve"}


def nota_reuniao(base, macro):
    """Render the meeting note from the same full-horizon estimates as the LaTeX tables."""
    grupos = {
        slug: base.loc[
            (base.tarefa == slug) & (base.horizonte == TAREFAS[slug].pred_len)
        ].set_index("modelo")["MAE_wm2"]
        for slug in SLUGS
    }
    linhas = [
        TITULO_REUNIAO,
        "",
        "The full runs and consolidation were verified. The initial failed ARIMA",
        "attempt was preserved. The final version used L-BFGS and switched to Powell",
        "only if L-BFGS failed to converge. Validation and test errors played no role",
        "in optimizer selection.",
        "",
        "### Cumulative macro-MAE at the full horizon (W/m²)",
        "",
        "| Model | 72 h | 30 d | 1 month | 6 months |",
        "|---|---:|---:|---:|---:|",
    ]
    for modelo in ORDEM:
        valores = [
            f"{serie.loc[modelo]:.2f}" if modelo in serie.index else "Not evaluated"
            for serie in grupos.values()
        ]
        nome = NOMES_MARKDOWN.get(modelo, modelo)
        linhas.append(f"| {nome} | " + " | ".join(valores) + " |")

    linhas.extend([
        "",
        "### Lowest full-horizon macro-MAE by task",
        "",
        "| Task | Leading method | Macro-MAE (W/m²) |",
        "| --- | --- | ---: |",
    ])
    for slug, serie in grupos.items():
        vencedor = serie.idxmin()
        nome = NOMES_MARKDOWN.get(vencedor, vencedor)
        linhas.append(f"| `{slug}` | {nome} | {serie.loc[vencedor]:.4f} |")

    linhas.extend([
        "",
        "All values come from the local protocol. Numbers published for other",
        "datasets are outside this comparison. Interpretation should also consider",
        "RMSE, MSE, nRMSE, R², variation across seeds, and site-level differences.",
        "",
        "### Extension records",
        "",
        "The full path to the macro-level metrics was",
        "`resultados/avaliacao_baselines_revisao_20260912/consolidado/metricas_macro.csv`.",
        "The table lists paths relative to the extension directory.",
        "",
        "| Path within the extension | Contents |",
        "| --- | --- |",
        "| `consolidado/metricas_macro.csv` | All metrics and evaluation horizons, "
        "both cumulative and at exact leads |",
        "| `consolidado/metricas_por_localidade.csv` | Ten sites, models, evaluation horizons, "
        "and individual and ensemble estimates |",
        "| `consolidado/variabilidade_sementes.csv` | Mean and sample standard deviation by "
        "metric and horizon. A single seed has no artificial zero standard deviation. |",
        "| Task and model directories | Run specifications, hashes, refitted models, "
        "training histories, raw and postprocessed forecasts, and run status |",
        "| `consolidado/auditoria_consolidacao.json` | Checks on the preservation of "
        "earlier results and the definition of the new MSE column |",
        "",
    ])
    return "\n".join(linhas)


def substituir_secao_reuniao(texto: str, nota: str) -> str:
    """Replace only the marked section, preserving the rest of the document verbatim."""
    linhas = texto.splitlines(keepends=True)
    marcadores = [i for i, linha in enumerate(linhas) if linha.strip() == MARCADOR_REUNIAO]
    if len(marcadores) != 1:
        raise ValueError("Expected exactly one results marker in the meeting notes.")
    inicio = marcadores[0] + 1
    while inicio < len(linhas) and not linhas[inicio].strip():
        inicio += 1
    titulos = {TITULO_REUNIAO, "## 9. Resultados da extensão experimental"}
    if inicio == len(linhas) or linhas[inicio].strip() not in titulos:
        raise ValueError("Expected the section 9 results heading after the marker.")

    fim = inicio + 1
    while fim < len(linhas) and not linhas[fim].startswith(("# ", "## ")):
        fim += 1
    while fim > inicio and not linhas[fim - 1].strip():
        fim -= 1
    quebra = "\r\n" if linhas[inicio].endswith("\r\n") else "\n"
    return "".join(linhas[:inicio]) + nota.replace("\n", quebra) + "".join(linhas[fim:])


def main():
    fonte = SAIDA / "consolidado"
    auditoria = json.loads((fonte / "auditoria_consolidacao.json").read_text(encoding="utf-8"))
    if not auditoria.get("inclui_todos_novos_baselines"):
        raise ValueError("A consolidacao deve conter todos os modelos completos.")
    macro = pd.read_csv(fonte / "metricas_macro.csv")
    base = estimativas_principais(macro)
    pasta = RAIZ / "artigos/revista_unificado/tables"
    produtos = {"benchmark_adicional_mae.tex": tabela_mae(base),
        "benchmark_adicional_completo.tex": tabelas_completas(base), "benchmark_adicional_sementes.tex": tabela_sementes(macro)}
    reuniao = RAIZ / "documentacao/REVISAO_BIBLIOGRAFICA_REUNIAO_ORIENTADOR.md"
    original = reuniao.read_bytes().decode("utf-8")
    atualizado = substituir_secao_reuniao(original, nota_reuniao(base, macro))
    for nome, texto in produtos.items():
        (pasta / nome).write_text(texto, encoding="utf-8")
    if atualizado != original:
        reuniao.write_bytes(atualizado.encode("utf-8"))
    m.salvar_json_atomico({"gerador": str(Path(__file__).resolve()), "sha256_gerador": m.sha256_arquivo(__file__),
        "fonte_metricas": str(fonte / "metricas_macro.csv"), "sha256_metricas": m.sha256_arquivo(fonte / "metricas_macro.csv"),
        "tabelas": [{"arquivo": str(pasta / n), "sha256": m.sha256_arquivo(pasta / n)} for n in produtos]},
        fonte / "rastreabilidade_tabelas.json")
    print("Tabelas e seção de resultados do documento único atualizadas.", flush=True)


if __name__ == "__main__":
    main()

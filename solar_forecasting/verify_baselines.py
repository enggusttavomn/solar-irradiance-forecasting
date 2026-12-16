"""Recompute persistence and annual seasonal naïve forecasts from NSRDB data."""

import argparse
from math import isclose

from analysis import HORIZONTES, Dados, Metricas, carregar
from analysis.summary import REFERENCIAS


def recalcular(tarefa: str) -> Dados:
    """Run the original test split in memory without training neural networks."""
    # Keep the analysis and checksum commands independent of the training stack.
    from .experiments import competitor_quantization_experiment as motor
    from .experiments.baseline_quantization import previsoes_referencias

    contexto = motor.preparar_contexto(tarefa, "refit")
    dados = Dados(macro={}, locais={})
    for variante, niveis in motor.VARIANTES:
        previsoes = previsoes_referencias(contexto, "teste", niveis, modelos=REFERENCIAS)
        for modelo, previsao in previsoes.items():
            locais, macro = motor.metricas(contexto, "teste", previsao, modelo, variante)
            for tabela, destino in ((locais, dados.locais), (macro, dados.macro)):
                for linha in tabela.itertuples(index=False):
                    chave = (linha.variante, linha.tarefa, linha.horizonte, linha.modelo)
                    # Macro scores have one row per comparison. Site scores add a location.
                    if destino is dados.locais:
                        chave = (*chave, linha.localidade)
                    if chave in destino:
                        raise ValueError(f"Duplicate result for {chave}")
                    destino[chave] = Metricas(
                        linha.MAE_wm2, linha.MSE_w2m4, linha.RMSE_wm2, linha.nRMSE, linha.R2
                    )
    return dados


def conferir(tarefa: str, publicados: Dados, calculados: Dados) -> None:
    """Match both sets of published baseline metrics by key, in any row order."""
    for tabela, resultados in zip(publicados, calculados, strict=True):
        chaves = {k for k in tabela if k[1] == tarefa and k[3] in REFERENCIAS}
        # Check in both directions so a missing forecast cannot silently reduce coverage.
        diferencas = chaves ^ resultados.keys()
        if diferencas:
            raise ValueError(f"Key missing or unexpected in {tarefa} — {min(diferencas)}")
        for chave, linha in resultados.items():
            for nome, atual, salvo in zip(Metricas._fields, linha, tabela[chave], strict=True):
                # Near zero, absolute tolerance handles round-off in the CSV conversion.
                if not isclose(atual, salvo, rel_tol=1e-12, abs_tol=1e-12):
                    raise ValueError(f"{chave} — {nome} recomputed {atual}, published {salvo}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", "--tarefa", dest="tarefa", metavar="TASK",
                        choices=HORIZONTES, help="Check one forecasting task. Defaults to all tasks.")
    opcoes = parser.parse_args()
    tarefas = (opcoes.tarefa,) if opcoes.tarefa else HORIZONTES
    total = 0
    try:
        publicados = carregar()
        for tarefa in tarefas:
            print(f"Recomputing {tarefa}...", flush=True)
            resultados = recalcular(tarefa)
            conferir(tarefa, publicados, resultados)
            locais, macro = len(resultados.locais), len(resultados.macro)
            total += (locais + macro) * len(Metricas._fields)
            print(f"Verified {locais} site rows and {macro} macro rows.")
    except ModuleNotFoundError as erro:
        parser.exit(1, f"{erro}. Check the dependencies in requirements/experiments.txt.\n")
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Verification failed — {erro}\n")
    print(f"Verified {total} values across both baselines.")


if __name__ == "__main__":
    main()

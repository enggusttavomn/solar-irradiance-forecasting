"""Recalcula persistência e sazonal ingênuo anual a partir dos dados NSRDB."""

import argparse
from math import isclose

from analise import HORIZONTES, Dados, Metricas, carregar
from analise.resumo import REFERENCIAS


def recalcular(tarefa: str) -> Dados:
    """Executa as rotinas originais em memória, sem treinar redes nem salvar saídas."""
    from .experimentos import experimento_quantizacao_concorrentes as motor
    from .experimentos.quantizacao_referencias import previsoes_referencias

    contexto = motor.preparar_contexto(tarefa, "refit")
    dados = Dados(macro={}, locais={})
    for variante, niveis in motor.VARIANTES:
        previsoes = previsoes_referencias(contexto, "teste", niveis, modelos=REFERENCIAS)
        for modelo, previsao in previsoes.items():
            locais, macro = motor.metricas(contexto, "teste", previsao, modelo, variante)
            for tabela, destino in ((locais, dados.locais), (macro, dados.macro)):
                for linha in tabela.itertuples(index=False):
                    chave = (linha.variante, linha.tarefa, linha.horizonte, linha.modelo)
                    if destino is dados.locais:
                        chave = (*chave, linha.localidade)
                    if chave in destino:
                        raise ValueError(f"Resultado duplicado para {chave}")
                    destino[chave] = Metricas(
                        linha.MAE_wm2, linha.MSE_w2m4, linha.RMSE_wm2, linha.nRMSE, linha.R2
                    )
    return dados


def conferir(tarefa: str, publicados: Dados, calculados: Dados) -> None:
    """Compara as duas grades completas da tarefa, independentemente da ordem."""
    for tabela, resultados in zip(publicados, calculados, strict=True):
        chaves = {k for k in tabela if k[1] == tarefa and k[3] in REFERENCIAS}
        diferencas = chaves ^ resultados.keys()
        if diferencas:
            raise ValueError(f"Chave ausente ou inesperada em {tarefa} — {min(diferencas)}")
        for chave, linha in resultados.items():
            for nome, atual, salvo in zip(Metricas._fields, linha, tabela[chave], strict=True):
                if not isclose(atual, salvo, rel_tol=1e-12, abs_tol=1e-12):
                    raise ValueError(f"{chave} — {nome} recalculado {atual}, publicado {salvo}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tarefa", choices=HORIZONTES, help="Executa apenas a tarefa indicada.")
    opcoes = parser.parse_args()
    tarefas = (opcoes.tarefa,) if opcoes.tarefa else HORIZONTES
    total = 0
    try:
        publicados = carregar()
        for tarefa in tarefas:
            print(f"Recalculando {tarefa}...", flush=True)
            resultados = recalcular(tarefa)
            conferir(tarefa, publicados, resultados)
            locais, macro = len(resultados.locais), len(resultados.macro)
            total += (locais + macro) * len(Metricas._fields)
            print(f"Conferidas {locais} linhas locais e {macro} linhas macro.")
    except ModuleNotFoundError as erro:
        parser.exit(1, f"{erro}. Confira as dependências de requirements/experimentos.txt.\n")
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Falha na verificação — {erro}\n")
    print(f"{total} valores conferidos nas duas referências.")


if __name__ == "__main__":
    main()

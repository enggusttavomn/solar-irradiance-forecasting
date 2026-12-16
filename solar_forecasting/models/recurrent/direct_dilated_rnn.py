"""Global DilatedRNN for direct multi-step prediction.

Each layer implements the recurrence

    h[t] = tanh(W_x x[t] + W_h h[t-d] + b)

Split the sequence by the time index modulo d. The same torch.nn.RNN processes all
residue classes, then the layer restores chronological order. This is equivalent to
keeping a queue of d states and avoids a Python loop over every hourly observation. The
scalar monthly model is implemented separately.
"""

from __future__ import annotations

from collections.abc import Sequence
import math

import torch
from torch import Tensor, nn


def _inteiro_positivo(valor: object, nome: str) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
        raise ValueError(f"{nome} deve ser um inteiro positivo.")
    return valor


class CamadaRNNDilatada(nn.Module):
    """Link each recurrent state to the state dilatacao time steps earlier."""

    def __init__(
        self,
        tamanho_entrada: int,
        tamanho_oculto: int,
        *,
        dilatacao: int,
    ) -> None:
        super().__init__()
        self.tamanho_entrada = _inteiro_positivo(
            tamanho_entrada, "tamanho_entrada"
        )
        self.tamanho_oculto = _inteiro_positivo(tamanho_oculto, "tamanho_oculto")
        self.dilatacao = _inteiro_positivo(dilatacao, "dilatacao")
        self.rnn = nn.RNN(
            input_size=self.tamanho_entrada,
            hidden_size=self.tamanho_oculto,
            num_layers=1,
            nonlinearity="tanh",
            batch_first=True,
        )

    def forward(self, x: Tensor) -> Tensor:
        if not isinstance(x, Tensor):
            raise TypeError("x deve ser um torch.Tensor.")
        if x.ndim != 3:
            raise ValueError("x deve ter forma (lote, tempo, variaveis).")
        if x.shape[0] < 1 or x.shape[1] < 1:
            raise ValueError("x nao pode conter lote ou sequencia vazios.")
        if x.shape[2] != self.tamanho_entrada:
            raise ValueError("A quantidade de variaveis de x e incompatível.")
        if not x.is_floating_point():
            raise TypeError("x deve possuir tipo de ponto flutuante.")

        # For dilation d, positions r, r+d, r+2d and so on form a standard RNN.
        # Sharing weights across residue classes recovers the original recurrence.
        saidas_por_residuo: list[Tensor] = []
        for residuo in range(min(self.dilatacao, x.shape[1])):
            subsequencia = x[:, residuo :: self.dilatacao, :]
            saida, _ = self.rnn(subsequencia)
            saidas_por_residuo.append(saida)

        cronologica = [
            saidas_por_residuo[indice % self.dilatacao][
                :, indice // self.dilatacao, :
            ]
            for indice in range(x.shape[1])
        ]
        return torch.stack(cronologica, dim=1)


class DilatedRNNDireta(nn.Module):
    """Encode all sites with one DilatedRNN and predict the entire future window.

    seq_len counts past steps and pred_len counts jointly predicted future steps.
    dilatacoes specifies each layer's recurrent stride. unidades provides one shared
    width or a width per layer. unidades_densas sets the final hidden width.

    num_localidades gives the site count. dimensao_embedding_localidade sets the site
    embedding width. Apply dropout before the forecasting head.
    """

    def __init__(
        self,
        *,
        seq_len: int,
        pred_len: int,
        dilatacoes: Sequence[int] = (1, 2, 4),
        unidades: int | Sequence[int] = 16,
        unidades_densas: int = 16,
        num_localidades: int,
        dimensao_embedding_localidade: int = 8,
        dropout: float = 0.0,
    ) -> None:
        super().__init__()
        self.seq_len = _inteiro_positivo(seq_len, "seq_len")
        self.pred_len = _inteiro_positivo(pred_len, "pred_len")
        self.num_localidades = _inteiro_positivo(
            num_localidades, "num_localidades"
        )
        unidades_densas = _inteiro_positivo(unidades_densas, "unidades_densas")
        dimensao_embedding_localidade = _inteiro_positivo(
            dimensao_embedding_localidade,
            "dimensao_embedding_localidade",
        )
        if (
            isinstance(dropout, bool)
            or not isinstance(dropout, (int, float))
            or not math.isfinite(dropout)
            or not 0.0 <= float(dropout) < 1.0
        ):
            raise ValueError("dropout deve pertencer a [0, 1).")

        dilatacoes = tuple(dilatacoes)
        if not dilatacoes:
            raise ValueError("dilatacoes nao pode ser vazia.")
        for dilatacao in dilatacoes:
            _inteiro_positivo(dilatacao, "dilatacao")
        if any(dilatacao > self.seq_len for dilatacao in dilatacoes):
            raise ValueError("Nenhuma dilatacao pode exceder seq_len.")

        if isinstance(unidades, int):
            larguras = (unidades,) * len(dilatacoes)
        else:
            larguras = tuple(unidades)
            if len(larguras) != len(dilatacoes):
                raise ValueError("unidades deve ter um valor por dilatacao.")
        for largura in larguras:
            _inteiro_positivo(largura, "unidades")

        camadas: list[nn.Module] = []
        tamanho_entrada = 1
        for dilatacao, largura in zip(dilatacoes, larguras, strict=True):
            camadas.append(
                CamadaRNNDilatada(
                    tamanho_entrada,
                    largura,
                    dilatacao=dilatacao,
                )
            )
            tamanho_entrada = largura
        self.camadas = nn.ModuleList(camadas)
        self.dilatacoes = dilatacoes
        self.larguras = larguras
        self.embedding_localidade = nn.Embedding(
            self.num_localidades,
            dimensao_embedding_localidade,
        )
        self.cabeca = nn.Sequential(
            nn.Linear(
                larguras[-1] + dimensao_embedding_localidade,
                unidades_densas,
            ),
            nn.ReLU(),
            nn.Dropout(float(dropout)),
            nn.Linear(unidades_densas, self.pred_len),
        )

    def forward(self, x: Tensor, ids_localidade: Tensor) -> Tensor:
        if not isinstance(x, Tensor) or not isinstance(ids_localidade, Tensor):
            raise TypeError("x e ids_localidade devem ser torch.Tensor.")
        if x.ndim == 2:
            x = x.unsqueeze(-1)
        if x.ndim != 3 or x.shape[1:] != (self.seq_len, 1):
            raise ValueError("x deve ter forma (lote, seq_len) ou (lote, seq_len, 1).")
        if not x.is_floating_point():
            raise TypeError("x deve possuir tipo de ponto flutuante.")
        if ids_localidade.ndim != 1 or len(ids_localidade) != len(x):
            raise ValueError("ids_localidade deve ter forma (lote,).")

        ids = ids_localidade.to(device=x.device, dtype=torch.long)
        if bool((ids < 0).any()) or bool((ids >= self.num_localidades).any()):
            raise ValueError("ids_localidade contem indice fora do intervalo.")

        representacao = x
        for camada in self.camadas:
            representacao = camada(representacao)
        estado_final = representacao[:, -1, :]
        combinado = torch.cat(
            (estado_final, self.embedding_localidade(ids)),
            dim=1,
        )
        return self.cabeca(combinado)


__all__ = ["CamadaRNNDilatada", "DilatedRNNDireta"]


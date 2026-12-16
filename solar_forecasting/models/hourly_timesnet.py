"""Compact TimesNet for direct, multi-step hourly GHI forecasts.

For each example, an FFT identifies the dominant frequencies. Each period reshapes the
sequence into a grid of cycles by within-cycle positions. Multiscale 2D kernels extract
patterns within and across cycles. Spectral amplitudes weight the resulting
representations before the residual connection.

Inputs have shape (batch, seq_len) or (batch, seq_len, 1). One forward pass produces
(batch, pred_len). The default setup uses 336 past hours to predict 72 future hours. An
optional site embedding is constant within each example.

The network reverses its own window normalization. Undo any external scaling before
setting negative and nighttime forecasts to zero.
"""

from __future__ import annotations

import math

import torch
from torch import Tensor, nn


def _inteiro_positivo(valor: object, nome: str) -> int:
    """Validate an integer hyperparameter and require a strictly positive value."""

    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
        raise ValueError(f"{nome} deve ser um inteiro positivo.")
    return valor


def fft_top_k_periods(x: Tensor, top_k: int) -> tuple[Tensor, Tensor]:
    """Find the strongest nonzero frequencies independently for each example.

    The input x has shape (batch, time, channels). Select top_k positive frequency bins
    and return integer periods and differentiable amplitudes, each of shape (batch,
    top_k). The discrete period for bin f is time // f. Amplitudes supply the weights
    for adaptive aggregation.
    """

    if not isinstance(x, Tensor):
        raise TypeError("x deve ser um torch.Tensor.")
    if x.ndim != 3:
        raise ValueError("x deve ter forma (lote, tempo, canais).")
    if x.shape[0] < 1 or x.shape[2] < 1:
        raise ValueError("x nao pode conter lote ou canais vazios.")
    if x.shape[1] < 2:
        raise ValueError("A FFT requer pelo menos dois instantes.")
    if not x.is_floating_point():
        raise TypeError("x deve possuir tipo de ponto flutuante.")
    top_k = _inteiro_positivo(top_k, "top_k")

    # The real FFT has floor(time / 2) positive frequency bins.
    # Slicing from index 1 excludes the DC component even when the mean
    # irradiance greatly exceeds the amplitude of the daily variation.
    espectro = torch.fft.rfft(x, dim=1)
    amplitudes = espectro.abs()
    n_frequencias_positivas = amplitudes.shape[1] - 1
    if top_k > n_frequencias_positivas:
        raise ValueError(
            "top_k excede a quantidade de frequencias nao nulas disponiveis."
        )

    # Select frequencies separately so an example's forecast cannot change
    # when unrelated time windows enter or leave the same batch.
    amplitudes_por_amostra = amplitudes.mean(dim=2)
    indices = torch.topk(
        amplitudes_por_amostra[:, 1:],
        k=top_k,
        dim=1,
    ).indices + 1
    periodos = torch.div(x.shape[1], indices, rounding_mode="floor")
    amplitudes_selecionadas = torch.gather(amplitudes_por_amostra, 1, indices)
    return periodos, amplitudes_selecionadas


# Alias retained for older experiment modules.
selecionar_periodos_fft = fft_top_k_periods


class InceptionBlock2D(nn.Module):
    """Apply parallel 2D convolutions with odd kernels at several scales."""

    def __init__(
        self,
        canais_entrada: int,
        canais_saida: int,
        *,
        num_kernels: int = 3,
    ) -> None:
        super().__init__()
        canais_entrada = _inteiro_positivo(canais_entrada, "canais_entrada")
        canais_saida = _inteiro_positivo(canais_saida, "canais_saida")
        num_kernels = _inteiro_positivo(num_kernels, "num_kernels")

        self.tamanhos_kernel = tuple(2 * indice + 1 for indice in range(num_kernels))
        self.convolucoes = nn.ModuleList(
            nn.Conv2d(
                in_channels=canais_entrada,
                out_channels=canais_saida,
                kernel_size=tamanho,
                padding=tamanho // 2,
            )
            for tamanho in self.tamanhos_kernel
        )
        for convolucao in self.convolucoes:
            nn.init.kaiming_normal_(
                convolucao.weight,
                mode="fan_out",
                nonlinearity="relu",
            )
            if convolucao.bias is not None:
                nn.init.zeros_(convolucao.bias)

    def forward(self, x: Tensor) -> Tensor:
        """Average the convolution outputs without changing the grid dimensions."""

        if x.ndim != 4:
            raise ValueError("x deve ter forma (lote, canais, ciclos, periodo).")
        resultados = torch.stack(
            [convolucao(x) for convolucao in self.convolucoes],
            dim=-1,
        )
        return resultados.mean(dim=-1)


# Keep the descriptive alias used in earlier experiments.
BlocoInception2D = InceptionBlock2D


class TimesBlock(nn.Module):
    """Add an amplitude-weighted blend of periodic features to the input."""

    def __init__(
        self,
        comprimento: int,
        d_model: int,
        d_ff: int,
        *,
        top_k: int = 3,
        num_kernels: int = 3,
    ) -> None:
        super().__init__()
        self.comprimento = _inteiro_positivo(comprimento, "comprimento")
        if self.comprimento < 2:
            raise ValueError("comprimento deve ser pelo menos 2.")
        self.d_model = _inteiro_positivo(d_model, "d_model")
        d_ff = _inteiro_positivo(d_ff, "d_ff")
        self.top_k = _inteiro_positivo(top_k, "top_k")
        if self.top_k > self.comprimento // 2:
            raise ValueError(
                "top_k excede as frequencias nao nulas do comprimento informado."
            )

        self.convolucao = nn.Sequential(
            InceptionBlock2D(
                self.d_model,
                d_ff,
                num_kernels=num_kernels,
            ),
            nn.GELU(),
            InceptionBlock2D(
                d_ff,
                self.d_model,
                num_kernels=num_kernels,
            ),
        )

    def _representacao_bidimensional(self, x: Tensor, periodo: int) -> Tensor:
        """Reshape time into cycles and positions within each cycle, then restore time
        order.
        """

        lote, comprimento, canais = x.shape
        comprimento_ajustado = math.ceil(comprimento / periodo) * periodo
        if comprimento_ajustado > comprimento:
            preenchimento = x.new_zeros(
                lote,
                comprimento_ajustado - comprimento,
                canais,
            )
            serie = torch.cat((x, preenchimento), dim=1)
        else:
            serie = x

        # Map (batch, time, channels) to (batch, channels, cycles, period).
        grade = (
            serie.reshape(lote, comprimento_ajustado // periodo, periodo, canais)
            .permute(0, 3, 1, 2)
            .contiguous()
        )
        grade = self.convolucao(grade)
        serie = (
            grade.permute(0, 2, 3, 1)
            .contiguous()
            .reshape(lote, comprimento_ajustado, canais)
        )
        return serie[:, :comprimento, :]

    def _representacoes_individuais(self, x: Tensor, periodos: Tensor) -> Tensor:
        """Process sample-specific periods while sharing convolutions for equal periods."""

        por_rank = [torch.zeros_like(x) for _ in range(self.top_k)]
        for periodo_tensor in torch.unique(periodos, sorted=True):
            ocorrencias = torch.nonzero(
                periodos == periodo_tensor,
                as_tuple=False,
            )
            indices_amostras = torch.unique(ocorrencias[:, 0], sorted=True)
            processadas = self._representacao_bidimensional(
                x.index_select(0, indices_amostras),
                int(periodo_tensor.item()),
            )
            for rank_tensor in torch.unique(ocorrencias[:, 1], sorted=True):
                rank = int(rank_tensor.item())
                indices_rank = ocorrencias[
                    ocorrencias[:, 1] == rank_tensor,
                    0,
                ]
                posicoes = torch.searchsorted(indices_amostras, indices_rank)
                por_rank[rank] = por_rank[rank].index_copy(
                    0,
                    indices_rank,
                    processadas.index_select(0, posicoes),
                )
        return torch.stack(por_rank, dim=-1)

    def forward(self, x: Tensor) -> Tensor:
        """Extract and combine the top_k periodic representations of x."""

        if not isinstance(x, Tensor):
            raise TypeError("x deve ser um torch.Tensor.")
        if x.ndim != 3:
            raise ValueError("x deve ter forma (lote, tempo, d_model).")
        if x.shape[0] < 1:
            raise ValueError("O lote nao pode ser vazio.")
        if x.shape[1] != self.comprimento or x.shape[2] != self.d_model:
            raise ValueError(
                "A forma temporal de x difere de (comprimento, d_model)."
            )

        periodos, amplitudes = fft_top_k_periods(x, self.top_k)
        empilhadas = self._representacoes_individuais(x, periodos)

        # Softmax produces weights that sum to one for each example.
        # The strongest frequency receives the largest share of the blend.
        pesos = torch.softmax(amplitudes, dim=1)[:, None, None, :]
        agregado = torch.sum(empilhadas * pesos, dim=-1)
        return x + agregado


def _codificacao_posicional(comprimento: int, d_model: int) -> Tensor:
    """Construct the fixed sinusoidal encoding for temporal positions."""

    posicao = torch.arange(comprimento, dtype=torch.float32).unsqueeze(1)
    divisores = torch.exp(
        torch.arange(0, d_model, 2, dtype=torch.float32)
        * (-math.log(10_000.0) / d_model)
    )
    codificacao = torch.zeros(comprimento, d_model, dtype=torch.float32)
    codificacao[:, 0::2] = torch.sin(posicao * divisores)
    if d_model > 1:
        codificacao[:, 1::2] = torch.cos(
            posicao * divisores[: codificacao[:, 1::2].shape[1]]
        )
    return codificacao.unsqueeze(0)


class TimesNetHorario(nn.Module):
    """Train one univariate TimesNet across sites and predict all horizons directly.

    seq_len and pred_len count past and future hours. The default history spans 14 days.
    d_model controls the embedding dimension and d_ff sets the internal convolution
    width.

    num_blocos sets the number of stacked TimesBlock layers. Each layer processes top_k
    frequencies with num_kernels convolution scales. Supply num_localidades to add a
    learned site embedding. dropout applies to the input representation and epsilon
    stabilizes the variance normalization in each window.
    """

    def __init__(
        self,
        *,
        seq_len: int = 336,
        pred_len: int = 72,
        d_model: int = 16,
        d_ff: int = 32,
        num_blocos: int = 2,
        top_k: int = 3,
        num_kernels: int = 3,
        num_localidades: int | None = None,
        dropout: float = 0.1,
        epsilon: float = 1e-5,
    ) -> None:
        super().__init__()
        self.seq_len = _inteiro_positivo(seq_len, "seq_len")
        if self.seq_len < 2:
            raise ValueError("seq_len deve ser pelo menos 2.")
        self.pred_len = _inteiro_positivo(pred_len, "pred_len")
        d_model = _inteiro_positivo(d_model, "d_model")
        d_ff = _inteiro_positivo(d_ff, "d_ff")
        num_blocos = _inteiro_positivo(num_blocos, "num_blocos")
        top_k = _inteiro_positivo(top_k, "top_k")
        num_kernels = _inteiro_positivo(num_kernels, "num_kernels")
        if top_k > self.seq_len // 2:
            raise ValueError("top_k excede as frequencias nao nulas de seq_len.")
        if (
            isinstance(dropout, bool)
            or not isinstance(dropout, (int, float))
            or not math.isfinite(dropout)
            or not 0.0 <= dropout < 1.0
        ):
            raise ValueError("dropout deve pertencer ao intervalo [0, 1).")
        if (
            isinstance(epsilon, bool)
            or not isinstance(epsilon, (int, float))
            or not math.isfinite(epsilon)
            or epsilon <= 0.0
        ):
            raise ValueError("epsilon deve ser positivo e finito.")
        if num_localidades is not None:
            num_localidades = _inteiro_positivo(
                num_localidades,
                "num_localidades",
            )

        self.d_model = d_model
        self.num_localidades = num_localidades
        self.epsilon = float(epsilon)

        # Circular padding wraps the input window at its endpoints, following
        # the TimesNet token embedding.
        self.embedding_valor = nn.Conv1d(
            in_channels=1,
            out_channels=d_model,
            kernel_size=3,
            padding=1,
            padding_mode="circular",
        )
        self.register_buffer(
            "codificacao_posicional",
            _codificacao_posicional(self.seq_len, d_model),
            persistent=False,
        )
        self.embedding_localidade = (
            nn.Embedding(num_localidades, d_model)
            if num_localidades is not None
            else None
        )
        self.dropout = nn.Dropout(float(dropout))
        self.blocos = nn.ModuleList(
            TimesBlock(
                self.seq_len,
                d_model,
                d_ff,
                top_k=top_k,
                num_kernels=num_kernels,
            )
            for _ in range(num_blocos)
        )
        self.normalizacoes = nn.ModuleList(
            nn.LayerNorm(d_model) for _ in range(num_blocos)
        )

        # A single projection maps the full context to the forecast horizon.
        # The default configuration predicts all 72 hours jointly from 336 hours.
        self.projecao_temporal = nn.Linear(self.seq_len, self.pred_len)
        self.projecao_saida = nn.Linear(d_model, 1)

    def _validar_entrada(self, x: Tensor) -> Tensor:
        if not isinstance(x, Tensor):
            raise TypeError("x deve ser um torch.Tensor.")
        if x.ndim == 2:
            x = x.unsqueeze(-1)
        elif x.ndim != 3:
            raise ValueError(
                "x deve ter forma (lote, seq_len) ou (lote, seq_len, 1)."
            )
        if x.shape[0] < 1:
            raise ValueError("O lote nao pode ser vazio.")
        if x.shape[1] != self.seq_len or x.shape[2] != 1:
            raise ValueError(
                "x deve ter forma (lote, seq_len) ou (lote, seq_len, 1)."
            )
        if not x.is_floating_point():
            raise TypeError("x deve possuir tipo de ponto flutuante.")
        if not bool(torch.isfinite(x).all()):
            raise ValueError("x contem valores nao finitos.")
        return x

    def _embedding_de_localidade(
        self,
        ids_localidade: Tensor | None,
        lote: int,
        dispositivo: torch.device,
    ) -> Tensor | None:
        if self.embedding_localidade is None:
            if ids_localidade is not None:
                raise ValueError(
                    "ids_localidade foi informado, mas num_localidades nao foi."
                )
            return None
        if ids_localidade is None:
            raise ValueError(
                "ids_localidade e obrigatorio quando num_localidades e usado."
            )
        if not isinstance(ids_localidade, Tensor):
            raise TypeError("ids_localidade deve ser um torch.Tensor.")
        if ids_localidade.ndim != 1 or ids_localidade.shape[0] != lote:
            raise ValueError("ids_localidade deve ter forma (lote,).")
        if ids_localidade.dtype == torch.bool or ids_localidade.is_floating_point():
            raise TypeError("ids_localidade deve conter indices inteiros.")

        ids = ids_localidade.to(device=dispositivo, dtype=torch.long)
        if bool((ids < 0).any()) or bool((ids >= self.num_localidades).any()):
            raise ValueError("ids_localidade contem indice fora do intervalo.")
        return self.embedding_localidade(ids)

    def forward(
        self,
        x: Tensor,
        ids_localidade: Tensor | None = None,
    ) -> Tensor:
        """Predict all future steps and return a tensor of shape (batch, pred_len).

        Compute each window's mean and variance over its observed history. Restore the
        input scale using those same statistics after the temporal projection.
        """

        x = self._validar_entrada(x)
        media = x.mean(dim=1, keepdim=True).detach()
        desvio = torch.sqrt(
            x.var(dim=1, keepdim=True, unbiased=False) + self.epsilon
        ).detach()
        normalizado = (x - media) / desvio

        representacao = self.embedding_valor(
            normalizado.transpose(1, 2)
        ).transpose(1, 2)
        representacao = representacao + self.codificacao_posicional.to(
            dtype=representacao.dtype
        )
        localidade = self._embedding_de_localidade(
            ids_localidade,
            lote=x.shape[0],
            dispositivo=x.device,
        )
        if localidade is not None:
            representacao = representacao + localidade.unsqueeze(1)
        representacao = self.dropout(representacao)

        for bloco, normalizacao in zip(
            self.blocos,
            self.normalizacoes,
            strict=True,
        ):
            representacao = normalizacao(bloco(representacao))

        futuro = self.projecao_temporal(
            representacao.transpose(1, 2)
        ).transpose(1, 2)
        previsao_normalizada = self.projecao_saida(futuro).squeeze(-1)

        media = media[:, 0, 0].unsqueeze(1)
        desvio = desvio[:, 0, 0].unsqueeze(1)
        return previsao_normalizada * desvio + media


__all__ = [
    "BlocoInception2D",
    "InceptionBlock2D",
    "TimesBlock",
    "TimesNetHorario",
    "fft_top_k_periods",
    "selecionar_periodos_fft",
]

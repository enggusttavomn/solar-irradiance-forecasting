"""Register the categorical embedding layers used by DeepNPTS in PyTorch.

In GluonTS 0.16.2, FeatureEmbedder stores its embedding layers in a Python list. The
forward pass uses those weights, but the optimizer and state_dict cannot discover them.
These subclasses wrap the same initialized layers in nn.ModuleList.

This makes site embeddings trainable and allows the serialized predictor to restore
their learned values.
"""

from __future__ import annotations

from typing import Any

from torch import nn

from gluonts.torch.model.deep_npts import (
    DeepNPTSNetworkDiscrete,
    DeepNPTSNetworkSmooth,
)


def _registrar_embeddings(rede: nn.Module) -> None:
    """Register existing embedding layers without reinitializing their weights."""

    embedders = rede.embedder.embedders
    if not isinstance(embedders, nn.ModuleList):
        rede.embedder.embedders = nn.ModuleList(list(embedders))


class DeepNPTSNetworkDiscreteRegistrada(DeepNPTSNetworkDiscrete):
    """Use the discrete DeepNPTS network with registered site embeddings."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        _registrar_embeddings(self)


class DeepNPTSNetworkSmoothRegistrada(DeepNPTSNetworkSmooth):
    """Use the smooth DeepNPTS network with registered site embeddings."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        _registrar_embeddings(self)


__all__ = [
    "DeepNPTSNetworkDiscreteRegistrada",
    "DeepNPTSNetworkSmoothRegistrada",
]

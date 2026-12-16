"""Global DeepAR and DeepNPTS models implemented with GluonTS."""

from solar_forecasting.models.probabilistic.deepar import DeepAR
from solar_forecasting.models.probabilistic.deepnpts import DeepNPTS

__all__ = ["DeepAR", "DeepNPTS"]

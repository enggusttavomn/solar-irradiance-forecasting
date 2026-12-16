"""Model interfaces for exploratory analyses and the historical monthly benchmark.

Earlier workflows import these functions directly. The monthly protocol groups
individual implementations into baselines, tabular, recurrent and probabilistic models.
Each study uses its own subset of these estimators.
"""

from __future__ import annotations

import json
from pathlib import Path
import re

import joblib
import numpy as np
import pandas as pd
from sklearn.neural_network import MLPRegressor
from xgboost import XGBRegressor


def _configuracao_xgboost(random_state: int, n_estimators: int) -> dict:
    """Configure regularized XGBoost for small chronological samples."""
    return {
        "n_estimators": n_estimators,
        "max_depth": 2,
        "learning_rate": 0.03,
        "min_child_weight": 4,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "reg_alpha": 0.1,
        "reg_lambda": 10.0,
        "objective": "reg:squarederror",
        "eval_metric": "mae",
        "random_state": random_state,
        "n_jobs": -1,
    }


def treinar_xgboost(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = 42,
) -> XGBRegressor:
    """Fit an XGBoost regressor to temporal features.

    X_train contains training features in chronological order. The corresponding targets
    are in y_train. Return the estimator fitted on the full training period.
    """
    # Select the tree count on the final chronological block of the training set.
    # Then refit using all training rows, leaving the test period untouched.
    n_estimators = 120
    if len(X_train) >= 30:
        corte_validacao = max(1, int(len(X_train) * 0.8))
        selector = XGBRegressor(
            **_configuracao_xgboost(random_state, n_estimators=600),
            early_stopping_rounds=30,
        )
        selector.fit(
            X_train.iloc[:corte_validacao],
            y_train.iloc[:corte_validacao],
            eval_set=[
                (X_train.iloc[corte_validacao:], y_train.iloc[corte_validacao:])
            ],
            verbose=False,
        )
        if getattr(selector, "best_iteration", None) is not None:
            n_estimators = max(1, int(selector.best_iteration) + 1)

    model = XGBRegressor(**_configuracao_xgboost(random_state, n_estimators))
    model.fit(X_train, y_train)
    return model


def treinar_mlp(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = 42,
) -> MLPRegressor:
    """Fit an MLPRegressor on the same time-ordered features as XGBoost.

    Return the fitted regressor for the training matrix X_train and targets y_train.
    """
    model = MLPRegressor(
        # A small hidden layer and strong L2 regularization limit variance
        # when only a short monthly series is available.
        hidden_layer_sizes=(8,),
        activation="relu",
        solver="lbfgs",
        alpha=0.05,
        max_iter=2000,
        random_state=random_state,
    )
    model.fit(X_train, y_train)
    return model


class VizinhosHistoricosPonderados:
    """Predict from a weighted neighborhood of historical observations.

    This deterministic smoother standardizes features using training statistics. The
    neighbor count grows with the square root of the sample size. Observed distances
    determine the kernel bandwidth, keeping test data out of parameter selection.
    DeepNPTS is a separate probabilistic model.
    """

    def __init__(self, k: int | None = None) -> None:
        self.k = k
        self.X_train_: np.ndarray | None = None
        self.y_train_: np.ndarray | None = None
        self.media_: np.ndarray | None = None
        self.escala_: np.ndarray | None = None
        self.feature_names_in_: list[str] | None = None

    def fit(
        self,
        X_train: pd.DataFrame | np.ndarray,
        y_train: pd.Series | np.ndarray,
    ) -> "VizinhosHistoricosPonderados":
        valores = np.asarray(X_train, dtype=float)
        alvos = np.asarray(y_train, dtype=float).ravel()
        if valores.ndim != 2 or len(valores) != len(alvos) or len(alvos) == 0:
            raise ValueError("X_train e y_train devem conter a mesma amostra nao vazia.")
        if self.k is not None and self.k < 1:
            raise ValueError("k deve ser positivo ou None.")
        self.feature_names_in_ = (
            list(map(str, X_train.columns)) if isinstance(X_train, pd.DataFrame) else None
        )
        self.media_ = valores.mean(axis=0)
        self.escala_ = valores.std(axis=0)
        self.escala_[np.isclose(self.escala_, 0.0)] = 1.0
        self.X_train_ = (valores - self.media_) / self.escala_
        self.y_train_ = alvos
        return self

    def predict(self, X_test: pd.DataFrame | np.ndarray) -> np.ndarray:
        if any(
            valor is None
            for valor in (self.X_train_, self.y_train_, self.media_, self.escala_)
        ):
            raise RuntimeError("O regressor precisa ser treinado antes da previsao.")
        if isinstance(X_test, pd.DataFrame) and self.feature_names_in_ is not None:
            faltantes = sorted(set(self.feature_names_in_) - set(map(str, X_test.columns)))
            if faltantes:
                raise ValueError(f"Features ausentes: {', '.join(faltantes)}")
            valores = X_test[self.feature_names_in_].to_numpy(dtype=float)
        else:
            valores = np.asarray(X_test, dtype=float)
        if valores.ndim != 2 or valores.shape[1] != self.X_train_.shape[1]:
            raise ValueError("X_test deve ter o mesmo numero de features do treino.")

        valores = (valores - self.media_) / self.escala_
        k = min(self.k or int(np.ceil(np.sqrt(len(self.y_train_)))), len(self.y_train_))
        previsoes = []
        for linha in valores:
            distancias = np.linalg.norm(self.X_train_ - linha, axis=1)
            indices = np.argsort(distancias, kind="stable")[:k]
            distancias_k = distancias[indices]
            if np.isclose(distancias_k[0], 0.0):
                iguais = indices[np.isclose(distancias_k, 0.0)]
                previsoes.append(float(np.mean(self.y_train_[iguais])))
                continue
            largura = max(float(np.median(distancias_k)), np.finfo(float).eps)
            pesos = np.exp(-0.5 * np.square(distancias_k / largura))
            previsoes.append(float(np.average(self.y_train_[indices], weights=pesos)))
        return np.asarray(previsoes)


def treinar_vizinhos_historicos(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = 42,
) -> VizinhosHistoricosPonderados:
    """Fit the historical-neighbor baseline with the shared random_state interface."""
    del random_state
    return VizinhosHistoricosPonderados().fit(X_train, y_train)


class KerasSequenceRegressor:
    """Expose the Keras RNN and LSTM regressors through fit and predict.

    Only GHI lag columns form the sequence. Feed them from oldest to newest. Moving
    averages and calendar features summarize the window or describe dates, so treating
    them as extra time steps would change the temporal meaning.
    """

    def __init__(
        self,
        tipo: str,
        units: int = 4,
        dense_units: int = 4,
        epochs: int = 120,
        batch_size: int = 16,
        learning_rate: float = 0.001,
        validation_split: float = 0.2,
        random_state: int = 42,
        verbose: int = 0,
    ) -> None:
        self.tipo = tipo.upper()
        self.units = units
        self.dense_units = dense_units
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.validation_split = validation_split
        self.random_state = random_state
        self.verbose = verbose
        self.model_ = None
        self.n_features_in_: int | None = None
        self.sequence_columns_: list[str] | None = None

    @staticmethod
    def _tensorflow():
        try:
            import tensorflow as tf
        except ImportError as exc:
            raise ImportError(
                "TensorFlow nao esta instalado. Instale as dependencias com "
                "`pip install -r requirements.txt` para treinar RNN e LSTM."
            ) from exc
        return tf

    @staticmethod
    def _ordenar_colunas_lag(colunas) -> list[str]:
        """Sort lag columns from t−12 through t−1 in chronological order."""
        pares = []
        for coluna in colunas:
            match = re.fullmatch(r"ghi_t-(\d+)", str(coluna))
            if match:
                pares.append((int(match.group(1)), str(coluna)))
        return [coluna for _, coluna in sorted(pares, reverse=True)]

    @staticmethod
    def _reshape(X: pd.DataFrame | np.ndarray) -> np.ndarray:
        if isinstance(X, pd.DataFrame):
            sequence_columns = KerasSequenceRegressor._ordenar_colunas_lag(X.columns)
            if not sequence_columns:
                raise ValueError("Nenhuma coluna de lag no formato ghi_t-k foi encontrada.")
            valores = X[sequence_columns].to_numpy(dtype=np.float32)
        else:
            valores = np.asarray(X, dtype=np.float32)
        if valores.ndim != 2:
            raise ValueError("A entrada dos modelos recorrentes deve ser uma matriz 2D.")
        return valores.reshape((valores.shape[0], valores.shape[1], 1))

    def _preparar_entrada(
        self,
        X: pd.DataFrame | np.ndarray,
        *,
        ajustar: bool = False,
    ) -> np.ndarray:
        if isinstance(X, pd.DataFrame):
            colunas = self._ordenar_colunas_lag(X.columns)
            if ajustar:
                self.sequence_columns_ = colunas
            elif self.sequence_columns_ is not None and colunas != self.sequence_columns_:
                raise ValueError("As colunas de lag da previsao diferem das usadas no treino.")
        return self._reshape(X)

    def fit(self, X_train: pd.DataFrame, y_train: pd.Series) -> "KerasSequenceRegressor":
        tf = self._tensorflow()
        tf.keras.backend.clear_session()
        tf.keras.utils.set_random_seed(self.random_state)
        try:
            tf.config.experimental.enable_op_determinism()
        except (AttributeError, RuntimeError):
            pass

        X_seq = self._preparar_entrada(X_train, ajustar=True)
        y_array = np.asarray(y_train, dtype=np.float32)
        self.n_features_in_ = X_seq.shape[1]

        if self.tipo == "RNN":
            camada_recorrente = tf.keras.layers.SimpleRNN(self.units, activation="tanh")
        elif self.tipo == "LSTM":
            camada_recorrente = tf.keras.layers.LSTM(self.units, activation="tanh")
        else:
            raise ValueError("tipo deve ser 'RNN' ou 'LSTM'.")

        self.model_ = tf.keras.Sequential(
            [
                tf.keras.layers.Input(shape=(self.n_features_in_, 1)),
                camada_recorrente,
                tf.keras.layers.Dense(self.dense_units, activation="relu"),
                tf.keras.layers.Dense(1, activation="sigmoid"),
            ]
        )
        self.model_.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=self.learning_rate),
            loss="mse",
        )

        callbacks = []
        if len(X_seq) >= 24 and self.validation_split > 0:
            callbacks.append(
                tf.keras.callbacks.EarlyStopping(
                    monitor="val_loss",
                    patience=15,
                    restore_best_weights=True,
                )
            )

        self.model_.fit(
            X_seq,
            y_array,
            epochs=self.epochs,
            batch_size=self.batch_size,
            validation_split=self.validation_split if callbacks else 0.0,
            shuffle=False,
            callbacks=callbacks,
            verbose=self.verbose,
        )
        return self

    def predict(self, X_test: pd.DataFrame) -> np.ndarray:
        if self.model_ is None:
            raise RuntimeError("O modelo recorrente precisa ser treinado antes da previsao.")
        X_seq = self._preparar_entrada(X_test)
        return self.model_.predict(X_seq, verbose=0).ravel()

    def save(self, output_path: str | Path) -> None:
        if self.model_ is None:
            raise RuntimeError("Nao ha modelo recorrente treinado para salvar.")
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.model_.save(str(output_path))
        output_path.with_suffix(".metadata.json").write_text(
            json.dumps(
                {
                    "tipo": self.tipo,
                    "sequence_columns": self.sequence_columns_,
                    "units": self.units,
                    "dense_units": self.dense_units,
                    "random_state": self.random_state,
                },
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )


def treinar_rnn(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = 42,
) -> KerasSequenceRegressor:
    """Train a SimpleRNN on the ordered GHI history."""
    return KerasSequenceRegressor("RNN", random_state=random_state).fit(X_train, y_train)


def treinar_lstm(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = 42,
) -> KerasSequenceRegressor:
    """Train an LSTM regressor on normalized GHI."""
    return KerasSequenceRegressor("LSTM", random_state=random_state).fit(X_train, y_train)


def salvar_modelo(model, output_path: str | Path) -> None:
    """Serialize a fitted estimator to the requested joblib path."""
    # Persist the fitted state so later runs can predict without retraining.
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix == ".keras" and hasattr(model, "save"):
        model.save(output_path)
    else:
        joblib.dump(model, output_path)

# Diagnosing the Transformer and Informer controls

This report records the investigation before the proposed change was
implemented. All four jobs finished training the unquantized control and
stopped when the new controls were checked against the previous ones.
The logs showed no memory errors, missing data, or training failures.

The pending audit message reflected numerical differences between
training runs on the **same CUDA device**. All four cases recorded
`novo_controle_por_dispositivo=false`. The CPU-to-CUDA migration policy
therefore did not apply.

## Verified evidence

- **All 36 checkpoints reproduced their forecasts with a maximum
  difference of zero.** The set comprised 12 new selection controls,
  12 original selection controls, and 12 original refit controls.
  The tolerance remained 1e-6 W/m².
- Each inference run was repeated without restoring the random number
  generator (RNG) state. Outputs were identical, and the global CUDA RNG
  state did not change. Targets were replaced with NaN during replay.
- Informer used a local generator with seed 0 during evaluation. Its
  evaluation sampling did not explain the differences between the old
  and new files.
- The old and new runners matched exactly in both selection and refitting
  for input windows, raw values, targets, identifiers, forecast origins,
  min–max scaling, and normalized arrays.
- The runners had identical initial states, configurations, batches,
  seeds, learning rates, regularization, patience, maximum epoch counts,
  and selected epoch counts.
- The model and GPU runner source files matched their original hashes.
  The only change in `experimento_multirresolucao.py` was the wrapper
  path string. Reverting that string in memory reproduced the original
  hash exactly. No source file was edited.

## Where the runs diverged

With the same weights and batch and a restored RNG state, the backend
used at the time (`warn_only=True`) produced identical outputs but slightly
different gradients across repetitions. PyTorch warned that the attention
backward pass used a nondeterministic algorithm. The test identified a
source of training variability. Checkpoint inference remained reproducible.

The original and new training curves started with very similar losses
and selected the same epochs. In Informer, discrete top-k decisions could
amplify small differences. This is a plausible mechanism, but the
investigation did not establish that it accounted for all pointwise
differences.

The table reports **full-horizon 2023 validation MAE for unquantized
controls**, in W/m². It measures variation across training runs. It gives
no estimate of the quantization effect or new 2024 test performance.

| Task | Model | Previous MAE | New MAE | Difference |
|---|---|---:|---:|---:|
| Daily, 30 days | Transformer | 44.469381 | 44.467647 | -0.001734 |
| Daily, 30 days | Informer | 45.244231 | 45.242915 | -0.001316 |
| Hourly, 72 hours | Transformer | 54.444250 | 54.435365 | -0.008885 |
| Hourly, 72 hours | Informer | 131.067300 | 131.088022 | +0.020721 |

For hourly Informer, the largest raw difference for an individual
prediction was 279.1758 W/m². The change in aggregate MAE was much smaller.
The earlier training run could not be reproduced exactly, so this
investigation did not approve the new control.

## Proposed change at the time of the investigation

For each of the four model–task pairs, three repetitions of the same batch
with `torch.use_deterministic_algorithms(True, warn_only=False)` produced
**bitwise-identical outputs and gradients** under automatic backend
selection. Strict SDPA MATH also passed. The first proposal was therefore
to enforce strict determinism after each call to `fixar_semente` while
retaining automatic backend selection. The results gave no reason to
force MATH.

The proposed pilot called for two identical short training runs with
multiple batches and updates, comparing weights, training curves, and
forecasts before any full run. The initial probe covered only forward and
backward passes and omitted `optimizer.step`. It could not establish
reproducibility of the entire training trajectory.

If the pilot succeeded, the plan was to use a versioned adapter limited
to these four pairs. Architecture, data, epochs, seeds, hyperparameters,
min–max scaling, and quantization would remain unchanged. The 12 existing
checkpoints and reports would be preserved for diagnosis. The control
and all three variants would be regenerated under the same strict
settings. The `ca56d204…` engine and the policy covering six migrations
could remain unchanged. Other completed pairs remained usable.

The diagnostic scripts issued no approvals, launched no additional full
training runs, and made no changes to the engines.

## Supporting records

| Artifact | Contents |
|---|---|
| [`indice.json`](indice.json) | Hashes of the four detailed reports, one per pair |
| [`resumo_replays.json`](resumo_replays.json) | Replay, repeated evaluation, configuration, epochs, and MAE |
| [`sonda_determinismo_estrito.json`](sonda_determinismo_estrito.json) | Three repetitions per backend and pair, without weight updates |
| [`diferenca_fonte_multirresolucao.json`](diferenca_fonte_multirresolucao.json) | Hash check after reverting the wrapper path in memory |
| [`metricas/`](metricas/) | Control comparisons without approval |

The original script paths were `scripts/investigar_controles_atencao.py`
and `scripts/sondar_determinismo_atencao.py`. The repository now contains
the [control investigation](../../../../codigo_fonte/analises_e_relatorios/investigar_controles_atencao.py)
and [determinism probe](../../../../codigo_fonte/analises_e_relatorios/sondar_determinismo_atencao.py)
under `codigo_fonte/analises_e_relatorios/`.

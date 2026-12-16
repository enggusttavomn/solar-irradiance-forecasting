> This report records an earlier audit. See the [subsequent scope revision](scope_revision.md) for the final choice of algorithms and the removal of the XGBoost additions.

# Pseudocode review — 2026-09-07

The review compared the three algorithms in `papers/unified_paper/sections/`, their wrapper `04_algorithms.tex` and the three blocks in `appendices/supplementary_algorithms.tex` with the implementation used in the unified study. The paths and line numbers below refer to the source files as they stood at the time of the audit.

## Corrections and clarifications

- **TimesNet.** For each sample, the amplitude at each frequency is the mean of the rFFT magnitudes across channels. Only positive frequency indices qualify for selection. The revised algorithm specifies the integer period, how far to extend the sequence with zero padding and how aggregation reuses the selected spectral amplitudes. Each of the two Inception blocks averages the outputs of 1×1 and 3×3 convolutions, with GELU between the blocks. The revision also specifies the input and temporal projection dimensions. See `solar_forecasting/hourly_timesnet.py:42`, `:115`, `:143`, `:192`, `:264`, `:389` and `:475`. The active configurations appear in `solar_forecasting/multiresolution_experiment.py:180` and `solar_forecasting/hourly_timesnet_experiment.py:125`.
- **DilatedRNN.** The revision specifies the C×1 input, C×16 hidden states, zero-based time indices, the last state at C−1 and the concatenated dimension of 16 + 8 = 24. The dilations (1, 2, 4), shared weights within each layer and zero initial states were already correct. See `solar_forecasting/direct_dilated_rnn.py:29`, `:69`, `:74`, `:163` and `:192`.
- **Main protocol.** The algorithm now saves validation forecasts before discarding each model used for epoch selection. It reverses scaling using the scale for each cutoff and applies a zero floor separately to each seed's predictions and to the ensemble. XGBoost undergoes two independent fits with a fixed budget. See `solar_forecasting/multiresolution_experiment.py:1237`, `:1384` and `:1861`.
- **Supplement.** The revision standardizes the notation `(r,C,H)` and explains that the hourly branch imports the original forecasts and adds only DilatedRNN with seed 42. It also details the XGBoost inputs and vector-valued trees. The ensemble averages raw forecasts in W/m² before applying the zero floor. The solar mask uses the midpoint of each interval and applies only to newly generated forecasts. See `solar_forecasting/multiresolution_experiment.py:464`, `:543`, `:888`, `:914`, `:2175` and `:2455`.

## Checks that required no changes

The background equations match the implementation for the per-sample amplitude calculation across channels, exclusion of the DC component, `floor(T/f)`, softmax over amplitudes, the TimesBlock residual connection and the recurrence `h[t−d]`.

Training uses Adam and normalized MSE. It restores the checkpoint with the lowest validation loss, then reinitializes the model with the same seed and trains for exactly `E*` epochs. The wrapper includes each algorithm once. The lead reviewer was responsible for documenting the deliberate differences between the compact implementation and the original TimesNet architecture in the methods section.

## Validation

All five files passed structural checks. Braces, LaTeX environments and `If`/`For` blocks were balanced, and all six algorithm labels were unique. The files passed `git diff --check`. The lead reviewer was responsible for compilation and page layout checks. This review changed four TeX files and this report. The experiments did not need to run again.

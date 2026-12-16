# Runtime estimate for the quantization experiments

**September 30, 2026, approximately 04:14 UTC**

This estimate was prepared for scheduling. It gave no guaranteed completion
date. The analysis left training, scientific settings, and running processes
unchanged.

## Estimated workload

The preliminary estimate for the six learned models on the 2019–2024
dataset was **24–48 hours** on the laptop, including all four variants,
all seeds, selection, and refitting. Selection alone could take
**12–24 hours**. The first daily DilatedRNN seed had yet to finish, so
the upper end of the range remained unverified. The plan called for
updating the estimate once that measurement was available. Audits,
convergence issues, and time spent awaiting control reviews could add
to the total.

Previously audited TimesNet results were imported, adding no training
time to this queue. ARIMA and the simple baselines required separate
estimates. Earlier measurements suggested lower costs than the neural
networks and XGBoost.

**CPU and GPU hours overlap.** The table estimates the time each resource
would be occupied. Summing all rows would overstate elapsed time.

| Workload | Observed evidence | Projection for four variants, selection and refit |
|---|---|---|
| Daily XGBoost | 765.93 and 710.55 s per seed during selection, with five seeds per variant | About 8–12 CPU hours, including the additional refit windows |
| Hourly XGBoost | 1,543.32 s for selection with seed 42 | About 3.5–6 CPU hours |
| Daily GRU on CUDA | Five seeds took 304.97 s in total during selection | About 0.7–1 GPU hour |
| Daily LSTM on CUDA | Five seeds took 495.95 s in total during selection | About 1–1.5 GPU hours |
| Daily DilatedRNN on CUDA | First seed still running after roughly 20 min | Main bottleneck, with throughput still unknown. At 20–30 min per seed, the total would be about 13–22 h including refitting. |
| Daily and hourly Transformer and Informer | Original times, including selection and refitting, multiplied by four yielded 4.42 + 2.80 + 0.85 + 0.34 h | Central estimate of 8.4 GPU hours, subject to CPU contention and the selected epoch counts |
| Hourly GRU, LSTM, and DilatedRNN | One seed per variant. No complete timing yet for the new CUDA runs. | Allow several hours of uncertainty, especially for DilatedRNN. The five daily runs cannot be extrapolated directly. |
| Monthly GRU, Transformer, and Informer at both horizons | Sum of the original selection and refit times multiplied by four | About 4.42 CPU hours in total, excluding monthly LSTM, DilatedRNN, and XGBoost |
| ARIMA across all four tasks | Earlier runs took 41.19 s for one month, 37.56 s for six months, 619.94 s for daily forecasts, and 1,825.33 s for hourly forecasts | Original total of about 42 min. The old procedure (seven orders plus refitting) and the new one (selection and refitting for four variants) required the same number of fits. Costs varied with model order and convergence attempts, so no firm estimate was available. |

The plan allowed completed controls to resume from their caches after
approval, avoiding retraining. A failed control check in the runner did
not imply loss of the corresponding checkpoints.

## Resources and bottlenecks

- The laptop had an Intel Core i7-8565U with four physical cores and eight
  threads, approximately 24 GiB of RAM, and a GTX 1650 Max-Q with 4 GiB
  of VRAM.
- Spot readings showed 100% total CPU use, about 4.2 GiB of available
  RAM, 22% to 28% GPU use, roughly 1.41 GiB of VRAM in use, and a GPU
  temperature of 66 °C. These readings were snapshots taken during the run.
- XGBoost used one internal worker. Its workload scaled with the 30 or
  72 forecast targets and, for daily forecasts, the five seeds.
- Daily DilatedRNN processed sequences of 365 points. Dilated recurrent
  connections and reconstruction of chronological order required many
  small indexing and stacking operations. High CPU use and low GPU use
  were consistent with the overhead of preparing and launching operations.
  The available profiling data could not establish a single cause.
- Free GPU capacity did not guarantee a faster overall run. Additional
  processes would also compete for CPU time, RAM, and bandwidth. Each
  demanding Python process received roughly half a core's worth of CPU
  time during the 3–4 second samples.
- The laptop retained the Balanced power plan. The estimate assumed it
  would stay on and plugged in during the queue. The active runner already
  prevented sleep.

## Scheduling recommendations recorded at the time

1. **Apply a global concurrency limit.** Count the learned model runners,
   statistical model runners, and audits together. Start with one GPU job
   and at most two demanding CPU jobs. Account for existing workers before
   a second runner adds two more.
2. **Prioritize monthly runs and GRU/LSTM when slots open.** These jobs
   could complete model–task pairs early. Reorder only future launches
   or wait for a natural checkpoint. Interrupting an active seed would
   lose its progress because each cache was saved only at completion.
3. **Reuse accepted caches.** Selection could resume at the first
   unfinished level. Repeating an audited control would add cost.
4. **Schedule expensive replay and full source reads outside peak
   training periods when possible.** Audits consumed CPU time and RAM
   and could slow training.
5. **Keep the GPU job limit unchanged while CPU use is at 100%.**
   Further concurrency for small jobs could be assessed after measuring
   elapsed time and memory. No gain had been demonstrated at this stage.
6. **Update estimates using measured throughput for each variant.**
   Quantization could change the selected epoch count, so one seed's
   duration was an unreliable multiplier. Epoch counts, seeds, and data
   had to match the run contracts.

These scheduling changes preserved architecture, numerical precision,
batches, seeds, epochs, data, and selection criteria. The proposal
excluded automatic mixed precision (AMP), backend changes, compilation,
sample reduction, and extra internal threads because those changes
would require new scientific validation.

## Historical runs

The 24–48 h estimate applied only to the learned models on the 2019–2024
dataset. The long history was expected to yield roughly five to seven
times as many training and refit windows, depending on the resolution
and input window. Its 45-month test period also increased inference cost.

On this hardware, the combined workload for the 2019–2024 dataset and
the matched long and short histories was expected to take **several days**.
A precise completion date required a measured historical seed. The
protocol called for completing and delivering the 2019–2024 results
before starting the historical stages.

## Evidence

The paths below retain the names recorded in the original estimate.

- `resultados/quantizacao_todos_modelos_20260929/atual/*/*/sem_quantizacao/selecao/seed*.json`
  recorded measured durations for the new controls.
- [`relatorios/quantizacao_todos_modelos_20260929/tempos_antigos.json`](tempos_antigos.json)
  preserved the original GRU, Transformer, and Informer timings. The
  `segundos` field combined selection and refitting.
- [`relatorios/quantizacao_todos_modelos_20260929/carga_cpu_snapshot.json`](carga_cpu_snapshot.json)
  recorded Python process utilization and memory over a sampling window.
- [`relatorios/quantizacao_todos_modelos_20260929/fila_aprendidos/atual/completa/runner.json`](fila_aprendidos/atual/completa/runner.json)
  and the logs recorded job order, start times, and status.
- ARIMA timings came from the statistical model audit of the
  `metadados_json` fields in the original robust caches.

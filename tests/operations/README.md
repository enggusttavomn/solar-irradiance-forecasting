# Operations tests

These tests cover monitoring, runtime estimates, control integration,
historical data, and process safeguards. Fixtures and simulations exercise
the controls without starting training jobs.

| Directory | Coverage |
| --- | --- |
| `tests/` | Data, models, metrics, experiments, and manuscript integrity |
| `tests/operations/` | Dashboards, queues, processes, recovery, and control integration |

## Running tests

Run commands from the repository root. To run the entire suite, use

```powershell
python -m pytest -q
```

To check only operations and compatibility with historical runs, use

```powershell
python -m pytest tests/operations -q
```

To run a single module, specify its path.

```powershell
python -m pytest tests/operations/test_quantization_progress_dashboard.py -q
```

## Adding tests

`pyproject.toml` restricts test discovery to `tests/`, including this
subdirectory, and selects `importlib` mode. The complementary JSON durability
tests share a single file.

Add new operations tests here. Use temporary `pytest` fixtures and mock
subprocesses. Keep test outputs out of `results/`.

The recovery finalizer now lives in
[`solar_forecasting/monitoring/finish_recovery_sequence.py`](../../solar_forecasting/monitoring/finish_recovery_sequence.py).
Its test runs in a fresh clone without the former local program in `tmp/`.

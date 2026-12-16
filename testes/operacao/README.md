# Operations tests

These tests cover monitoring, runtime estimates, control integration,
historical data, and process safeguards. Fixtures and simulations exercise
the controls without starting training jobs.

| Directory | Coverage |
| --- | --- |
| `testes/` | Data, models, metrics, experiments, and manuscript integrity |
| `testes/operacao/` | Dashboards, queues, processes, recovery, and control integration |

## Running tests

Run commands from the repository root. To run the entire suite, use

```powershell
python -m pytest -q
```

To check only operations and compatibility with historical runs, use

```powershell
python -m pytest testes/operacao -q
```

To run a single module, specify its path.

```powershell
python -m pytest testes/operacao/test_painel_progresso_quantizacao.py -q
```

## Adding tests

`pyproject.toml` restricts test discovery to `testes/`, including this
subdirectory, and selects `importlib` mode. The complementary JSON durability
tests share a single file.

Add new operations tests here. Use temporary `pytest` fixtures and mock
subprocesses. Keep test outputs out of `resultados/`.

The recovery finalizer now lives in
[`codigo_fonte/acompanhamento/finalizar_sequencia_recuperacao.py`](../../codigo_fonte/acompanhamento/finalizar_sequencia_recuperacao.py).
Its test runs in a fresh clone without the former local program in `tmp/`.

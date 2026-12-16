# Test suite

Run all automated tests from the repository root.

```bash
python -m pytest -q
```

Tests cover data, models, metrics, forecasts, file generation, manuscript
integrity, audit requirements, and recovery from interrupted runs. See
[`operations/`](operations/) for monitoring and local operations tests.

This directory also includes the tests that previously lived in `tests/`.
When filenames overlapped, the tests were either renamed or grouped by
topic. The reorganization log records their original locations.

Use synthetic data and temporary pytest directories for new tests. Keep
test outputs separate from the research results.

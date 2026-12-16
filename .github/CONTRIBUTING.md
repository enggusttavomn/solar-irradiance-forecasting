# Contributing

Write new documentation and commit messages in English. Keep the English
and Portuguese manuscripts in sync. Describe what changed, why it matters,
and how you verified the result.

## Choose the right branch

| Scope | Target branch | Checks with Python 3.12 |
|---|---|---|
| Undergraduate thesis (TCC), historical code, and tools | `main` | Create a virtual environment, run `python -m pip install -r requirements-test.txt`, then run `python -m pytest -q`. |
| Undergraduate research paper | [`ic`](https://github.com/enggusttavomn/solar-irradiance-forecasting/blob/ic/CONTRIBUTING.md) | From the root of the `ic` checkout, run `python -m verificacao` and `python -m unittest discover -s tests -v`. |

The two studies have independent histories. Start a short-lived branch from
the target branch and open your pull request against that same branch.
Remove the temporary branch after merging. Before your first commit, check
your name and email with `git var GIT_AUTHOR_IDENT`.

## Dependencies and Overleaf

Historical manifests record the hash of `requirements.txt`. Before updating
the thesis environment, preserve the exact dependency file used in the
experiments and verify that the results remain reproducible. Review routine
updates together. Dependabot may open separate security updates.

The thesis workflow requires a manual start and a dedicated Overleaf project.
Set `TCC_OVERLEAF_PROJECT_ID` to the thesis project in the repository variables
for Actions or in the local environment for PowerShell. The former default
destination now hosts the English research paper. Keep the thesis separate.
See the [publication guide](../artigos/revista_unificado/README.md#overleaf-publication).
Use the [research paper sources](https://github.com/enggusttavomn/solar-irradiance-forecasting/tree/ic/artigos)
for the current study and apply editorial changes to both languages.

## Where to work on `main`

- Keep related functions, programs, and commands in `codigo_fonte/<task>/`.
  The [command catalog](../codigo_fonte/COMANDOS.md) lists the entry points.
  Run `python -m codigo_fonte.<area>.<module>` from the repository root.
- Give each run a separate directory in `resultados/` for forecasts,
  metrics, trained models, and manifests. Put analyses and audits in
  `resultados/relatorios/` and exported PDFs in `resultados/pdf/`.
- Use `documentacao/` for guides and protocols, `artigos/` for manuscripts,
  `dados/` for inputs, and `testes/` for tests. Local operations tests belong
  in `testes/operacao/`.
- Use `tmp/` for local previews. Keep environments, caches, and intermediate
  files with no research value out of version control.

Read the [directory guide](../documentacao/estrutura_do_projeto.md) before
adding or moving files. The [migration record](../documentacao/organizacao/reorganizacao_codigo_20261027.json)
tracks archived sources used in earlier audits. Historical manifests retain
the original execution details.

## Preserve the research record

- Keep credentials in a local `.env` or the configured credential store.
- Regenerate tables and figures from code. Avoid manual edits to generated files.
- For each new run intended for publication, record the configuration, seeds,
  environment, completion status, and input hashes.
- Preserve previous evidence and document methodological limitations.
- Avoid large binaries when verified source files and generators suffice.

## Submit a pull request

Explain the problem, the change, and how you tested it. If any numbers
changed, identify the inputs, command, and affected outputs. Keep scientific
changes separate from unrelated code reorganization. Confirm that the test
suite passes.

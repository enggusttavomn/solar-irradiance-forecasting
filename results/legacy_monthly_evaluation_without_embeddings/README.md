# Superseded monthly run with unregistered embeddings

**Do not use any CSV, model, or numerical result from this directory in the
thesis, a paper, or a submission.** Use the [reference monthly
evaluation](../canonical_monthly_evaluation/) for the earlier monthly papers.
The [results index](../README.md) lists the sources for other studies.

This directory preserves an earlier run of the optional global pipeline.
DeepNPTS did not correctly register the categorical embeddings. The later
reference run fixed the registration and superseded this run.

## Why the status and earlier description differ

An earlier note described an interrupted attempt, with an incomplete
stage and `fonte_artigos_atuais: false`. It pointed to
`results/corrected_monthly_evaluation/` as the source in use at that
time. The preserved [status file](status_execucao.json) records a resumed
run that reached `etapa: concluido` with
`detalhes.fonte_artigos_atuais: true`. Those fields describe the run when
it finished. The subsequent embedding correction supersedes that designation.

Run any future evaluation in a new, empty directory. Complete every stage
and pass all validation checks before analysis. A completed rerun is a
separate experiment and does not automatically update a manuscript.

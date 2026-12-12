# Attribution-aware legal retrieval

Can a retrieval system tell who advanced an objection and whether the deciding court accepted it? This pilot uses published Italian Constitutional Court decisions. A judgment may match both a query about an objection and a different query about its rejection.

## Start here

- [LaTeX manuscript](main.tex) — task, related work and planned comparisons.
- [Corpus and provenance](data/README.md) — official archive and snapshot procedure.
- [Pilot protocol](protocol/pilot.md) — sampling, annotation, splits and analysis.
- [Evidence records](data/seed.json) — two real decisions with paragraph locators and author-written Italian summaries.
- [Evaluation](scripts/evaluate.py) — standard-library scorer for paired passage retrieval.

Run from the root with Python 3.9 or later:

```sh
python3 scripts/evaluate.py data/paired_queries.json data/example_run.json
```

The example ranking deliberately makes one attribution error. Its output illustrates the metric only. The [50-decision sample and pilot BM25 run](data/pilot/README.md) are available. Independent expert adjudication is pending.

## Writing in Overleaf

Use the repository root as the project root and select `main.tex` with pdfLaTeX. Edit the body in `paper/study.tex` and references in `paper/references.bib`. Local build: `latexmk -pdf main.tex`. Synchronize Overleaf edits to GitHub before starting a new editing session elsewhere.

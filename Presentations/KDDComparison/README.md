# KDD Comparison Presentation

This folder contains a three-slide Beamer presentation comparing:

1. the old generic KDD machine-learning pipeline wording,
2. the updated LocalLingo KDD pipeline wording,
3. a table explaining the updated LocalLingo KDD blocks.

The project-specific rationale for the updated LocalLingo diagram is documented in
[`LocalLingoKDDJustification.md`](LocalLingoKDDJustification.md). Use that note to
avoid presenting the diagram as a model-training pipeline; it is a KDD-inspired
software and local-inference workflow.

Main file:

```bash
KDDComparison.tex
```

Build from this folder with:

```bash
pdflatex KDDComparison.tex
```

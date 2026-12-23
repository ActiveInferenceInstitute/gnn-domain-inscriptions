# Ancient inscriptions and damaged texts: which missing mark would resolve an attribution?

**Status: unreleased research preprint; no DOI assigned.** Publication-ready manuscript for Ancient inscriptions and damaged texts in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

Which missing mark would resolve an attribution?

## Findings

- **Gate passes:** 24 groups / 96 witnesses; group split disjoint; related
  witnesses same split; preserved characters supply evaluable masks (384) and
  query outcomes; contextual restorer beats n-grams; entropy reveals reduce
  held-out character log loss monotonically.
- **Held-out restoration (character log loss / date MAE):**
  - `character_ngrams` q=0: **2.1540** / **134.81 years**.
  - `contextual_restorer` q=0: **1.3733** / **21.25 years**.
  - Entropy reveals: q=1 **1.1955** / 21.25 (96 remaining chars); q=2
    **1.0691** / 21.25 (64 remaining); q=3 **0.8480** / 21.25 (32 remaining).
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-inscriptions.pdf`, `paper/gnn-domain-inscriptions.html` and `paper/receipt.json`.

## Scope and boundary

Release a fragment browser showing incompatible readings and their support. Artificial masks supply ground truth only on preserved material. Genuine losses remain unresolved without independent evidence.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.

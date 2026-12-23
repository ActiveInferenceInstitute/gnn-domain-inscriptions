# Abstract

**Context.** Ancient inscriptions and damaged texts: which missing mark would resolve an attribution? This study addresses **Which missing mark would resolve an attribution?** within the Active Inference Institute GNN program, field: Humanities.

**Approach.** - Pinned synthetic corpus: 24 inscription groups (16 development, 8 held-out),
  4 related witnesses per group (96 fragments), 20 glyphs each over 10-symbol
  alphabet, 6 provenance strata (3 periods × 2 regions). Each stratum follows a
  cyclic-stride transition (stride 1/6/2/7/3/8) with 15% noise; true dates are
  period years 300/600/900 ± 50 years.
- Artificial masks: 4 positions per fragment (**384 masked preserved
  characters**, 128 held-out); every mask hides a preserved synthetic character
  with ground truth (`mask_source: preserved_character`), so query outcomes are
  evaluable; related witnesses stay in the same group split.
- Models and reveal policy:
  - `character_ngrams`: global pooled bigram model on development visible
    transitions, add-0.5 smoothing; date baseline predicts development mean.
  - `contextual_restorer`: six stratum-specific bigram models, posterior over
    strata from visible adjacent pairs, posterior-predictive masked character
    distribution; date = posterior expected period year.
  - Entropy-based reveals q=0..3: reveal the masked position minimizing expected
    total predictive entropy of remaining masked characters. Revealed chars are
    fed back into posterior/context for the next prediction.
- 7 tests, 5 evidence files (protocol, corpus data, restoration results,
  analysis, report), deterministic replay manifest.

**Findings.** - **Gate passes:** 24 groups / 96 witnesses; group split disjoint; related
  witnesses same split; preserved characters supply evaluable masks (384) and
  query outcomes; contextual restorer beats n-grams; entropy reveals reduce
  held-out character log loss monotonically.
- **Held-out restoration (character log loss / date MAE):**
  - `character_ngrams` q=0: **2.1540** / **134.81 years**.
  - `contextual_restorer` q=0: **1.3733** / **21.25 years**.
  - Entropy reveals: q=1 **1.1955** / 21.25 (96 remaining chars); q=2
    **1.0691** / 21.25 (64 remaining); q=3 **0.8480** / 21.25 (32 remaining).
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

**Scope.** Synthetic 24-group cyclic-stride corpus with six provenance strata and 10
glyphs; **no licensed real inscription corpus, Ithaca weights, transcription
states or parallel editions were downloaded**. Masks hide preserved synthetic
characters only; authentic losses remain unresolved without independent
evidence and no historical or provenance claim follows. See
docs/review.md (`docs/review.md`).

**Outlook.** The verified pilot and manuscript provide a reproducible baseline for follow-up analyses under the stated gate and release boundary. See [@fig:design], [@fig:results], [@fig:sensitivity] and [@fig:checks].

**Keywords:** humanities; paired simulation; evidence registry; reproducibility

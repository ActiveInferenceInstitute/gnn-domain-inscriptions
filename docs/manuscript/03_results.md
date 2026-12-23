# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic inscription pilot for GNN Research Study 28. No remote write or public release occurred.

## Gate checks

- Groups **24** (development 16, held out 8); witnesses **96**; group split disjoint: **True**; related witnesses same split: **True**.
- Preserved characters supply evaluable masks: **True** (384 masked preserved chars); query outcomes evaluable: **True**; contextual beats n-grams: **True**; entropy reveals reduce log loss: **True**.

## Held-out restoration by model and query count

| Scenario | Query budget | Remaining masked chars | Character log loss | Date MAE (years) | Revealed |
|---|---:|---:|---:|---:|---:|
| character_ngrams | 0 | 128 | 2.1540 | 134.81 | 0 |
| contextual_restorer + entropy reveals | 0 | 128 | 1.3733 | 21.25 | 0 |
| contextual_restorer + entropy reveals | 1 | 96 | 1.1955 | 21.25 | 32 |
| contextual_restorer + entropy reveals | 2 | 64 | 1.0691 | 21.25 | 64 |
| contextual_restorer + entropy reveals | 3 | 32 | 0.8480 | 21.25 | 96 |

## Interpretation boundary

Synthetic 24-group cyclic-stride corpus with six provenance strata and 10 glyphs; no licensed real inscription corpus, Ithaca weights, transcription states or parallel editions were downloaded. Artificial masks hide preserved synthetic characters only so query outcomes are evaluable; authentic losses remain unresolved without independent evidence. Contextual restoration and entropy-based reveals improve held-out character loss and date error, but no historical or provenance claim follows.

# Discussion

## What the evidence supports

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

The comparison is bounded by the recorded gate and release boundary: Release a fragment browser showing incompatible readings and their support. Artificial masks supply ground truth only on preserved material. Genuine losses remain unresolved without independent evidence.

## Relation to prior work and program context

The anchors recorded for this study @anchor28x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic 24-group cyclic-stride corpus with six provenance strata and 10
glyphs; **no licensed real inscription corpus, Ithaca weights, transcription
states or parallel editions were downloaded**. Masks hide preserved synthetic
characters only; authentic losses remain unresolved without independent
evidence and no historical or provenance claim follows. See
docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Begin with one fragment and candidate readings. Add scribal conventions, dates, regions and potentially related copies. Move from filling gaps to choosing which evidence a scholar should inspect. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Ancient inscriptions and damaged texts is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.

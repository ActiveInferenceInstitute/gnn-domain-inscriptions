# Introduction

Release a fragment browser showing incompatible readings and their support. Artificial masks supply ground truth only on preserved material. Genuine losses remain unresolved without independent evidence.

This paper reports **Ancient inscriptions and damaged texts** in the GNN program's Sequential search track at stage `Explore`. The motivating question is: **Which missing mark would resolve an attribution?** The study tests the comparison "Mask preserved characters and split related inscriptions together. Compare character n-grams, a contextual restorer and entropy-based reveals. Score held-out character log loss and date error by query count." in a bounded local design.

**Research questions and contributions.** The pilot builds: - Pinned synthetic corpus: 24 inscription groups (16 development, 8 held-out),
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
   It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor28x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | Which missing mark would resolve an attribution? |
| Field / program | Humanities / Sequential search |
| Mechanism | Infer text, provenance and damage from visible characters and metadata. Reveal a masked span, consult a parallel or abstain. Prefer calibrated restorations with few inspections. |
| Comparison | Mask preserved characters and split related inscriptions together. Compare character n-grams, a contextual restorer and entropy-based reveals. Score held-out character log loss and date error by query count. |
| Data | Pinned licensed corpus with transcription states, linkage across fragments and parallels, and edition metadata. Mark which text was preserved before artificial masking. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).

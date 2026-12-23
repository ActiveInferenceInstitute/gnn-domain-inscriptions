# Protocol, review and gate disposition

- **Question:** Which missing mark would resolve an attribution?
- **Pinned synthetic protocol:** 24 groups (16 development, 8 held out), 4
  witnesses/group, 20-symbol texts over 10 glyphs, 6 strata (3 periods × 2
  regions) with cyclic strides 1/6/2/7/3/8 and 15% noise; 4 artificial masks per
  fragment on preserved characters (384 total; 128 held out); query budgets
  q=0..3. Models: global bigram n-gram baseline (add-0.5) vs contextual
  restorer with stratum posterior and posterior-predictive masked symbol
  distribution; entropy reveal minimizes expected total remaining predictive
  entropy; dates: development mean vs posterior expected period year.
- **Gate satisfied locally:** group split disjoint and witnesses stay grouped;
  preserved-character masks and query outcomes evaluable; contextual beats
  n-grams on held-out char log loss and date MAE; entropy reveals reduce log
  loss monotonically; deterministic replay.
- **Findings:** held-out char log loss / date MAE: n-grams 2.1540 / 134.81 yr;
  contextual q=0 1.3733 / 21.25 yr; contextual with entropy reveals q=1
  1.1955, q=2 1.0691, q=3 0.8480 (date 21.25 throughout); remaining masked
  chars 128/96/64/32; 96 reveals at q=3.
- **Out of scope:** real licensed inscription corpus, Ithaca weights, authentic
  lacunae/damage, witness linkage uncertainty, scribal conventions, parallel
  consultation and abstention policies.
- **Boundary:** synthetic protocol only; no remote/public/archive action; prior
  receipts preserved; authentic losses explicitly out of scope.

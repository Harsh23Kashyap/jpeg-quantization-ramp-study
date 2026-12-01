# IDEAS

Quick depth: 3 candidates, no literature search.

## Candidates

1. Ramp control (chosen). Replace the search with one fixed table: the expected order statistics of the paper's sorted random sampler, `q_k = round(s + (e - s)(k + 1) / 65)` along the zig-zag index k, with (s, e) picked on the development slice only to match quality 50's compression rate. Score it against quality 50 and against the best sorted random table picked on the same development slice, all on held-out images. Tests whether the average shape that sorting imposes is what helps ResNet50. Cost: a handful of settings on the evaluation cohort.
2. Size of the selection effect. Pick the best of M sorted tables on a tuning split for M in {1, 4, 16, 64} and measure how much of the tuning-split gain survives on held-out images. Tests Weakness 1 directly, but needs about 85 table evaluations at full cohort scale, and the paper's Table 1 and Figs. 7 to 9 already show the shrinkage in aggregate.
3. Chroma allocation. Apply the sorted table to luma only and keep the standard chroma table, against the same table on all three components. Tests whether part of the gain comes from coarser chroma. The paper does not say which it did, so neither arm would be a reproduction.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is DeepN-JPEG (Liu et al., 2018), as described in Sec. 2.2 of the paper: a DNN-oriented table built from frequency-band statistics with few parameters. Candidate 1 differs in that its two parameters come from the paper's own sampler and it is judged on held-out images against both standard JPEG and the search winner. Whether later work ran this comparison is unknown.

## Chosen hypothesis

Candidate 1.

Mechanism: sorting 64 uniform draws on [s, e] and laying them along the zig-zag path gives tables whose expected profile is the straight line above. At equal compression rate this line is finer than the standard quality-50 table at the first few coefficients and coarser in the middle band. If that profile is the cause of the gain, the fixed ramp carries it without any search.

H1: on the evaluation cohort, the ramp at an aggregate compression rate at least that of quality 50 beats quality 50 in top-1 (paired), and its top-1 lies within 0.5 points of the development-selected sorted winner.

Outcomes that can be told apart:

- Shape explains: ramp minus quality 50 has a 95% interval above 0, and ramp minus winner is inside plus or minus 0.5 points.
- Search adds: winner minus ramp above 0.5 points (interval excluding the margin).
- No held-out gain from shape: ramp minus quality 50 inside plus or minus 0.5 points (equivalence).
- Inconclusive: none of these intervals settles, at the cohort size fixed in PROTOCOL.md.

Mechanism check: the ramp's own 64 values in a fixed random arrangement (shuffled ramp). If ordering matters, the shuffled ramp falls below the standard curve at its compression rate, as uniform random tables do in the paper.

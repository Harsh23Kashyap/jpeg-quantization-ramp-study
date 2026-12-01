# CLAIMS

Every sentence and number meant for the site or for Harsh's outreach facts. The same records, with display values, are in claims.json. Evidence pointers are package-relative files, with a JSON pointer or a section name after the #.

## C1

On 2,000 held-out images, the ramp table minus standard quality 50 in mean true-class log-probability is -0.0069 nats, 95% interval [-0.0300, 0.0161]; the registered target, a lower bound above 0, is missed.

- Label: actual local execution, separately implemented local validation, clean rerun
- Evidence: `results/extension/run-1/analysis.json#/primary_ramp_vs_q50_logp/diff`; `results/extension/run-1/analysis.json#/primary_ramp_vs_q50_logp/ci95`; `results/extension-run.json#/primary_endpoint/target_met`; `results/extension-run-1-validation.json#/recomputed/primary_endpoint`; `results/rerun.json#/matched`

## C2

The 90% interval [-0.0264, 0.0127] lies inside the equivalence margin of plus or minus 0.04 nats, so the registered outcome is "no held-out gain from shape: ramp equivalent to quality 50" and H1 is not supported.

- Label: actual local execution, separately implemented local validation, clean rerun
- Evidence: `results/extension/run-1/analysis.json#/primary_ramp_vs_q50_logp/ci90`; `results/extension/run-1/analysis.json#/verdict_primary`; `PROTOCOL.md#Hypothesis`

## C3

The rate match held: aggregate compression rate 22.97 for the ramp against 22.98 for quality 50 (floor: 0.99 times quality 50).

- Label: actual local execution, separately implemented local validation
- Evidence: `results/extension/run-1/analysis.json#/cr_aggregate/ramp`; `results/extension/run-1/analysis.json#/cr_aggregate/q50`; `results/extension/run-1/analysis.json#/cr_check/ramp`

## C4

Mean true-class log-probability was -1.966 nats for the ramp and -1.960 for quality 50.

- Label: separately implemented local validation
- Evidence: `results/extension-run-1-validation.json#/recomputed/logp_mean/ramp`; `results/extension-run-1-validation.json#/recomputed/logp_mean/q50`

## C5

Quality 50 got 1,122 of 2,000 images right (top-1) and the ramp got 1,135 of 2,000; ramp minus quality 50 is +0.65 points, 95% interval [-0.30, 1.65], McNemar 55 against 42, p = 0.22.

- Label: actual local execution, separately implemented local validation
- Evidence: `results/extension-run-1-validation.json#/recomputed/top1_count/q50`; `results/extension-run-1-validation.json#/recomputed/top1_count/ramp`; `results/extension/run-1/analysis.json#/ramp_vs_q50_top1`

## C6

With 97 discordant images (floor 50) the top-1 comparison counts as informative, and its registered verdict is also "no held-out gain from shape" (90% interval [-0.15, 1.50], margin plus or minus 2 points).

- Label: actual local execution, separately implemented local validation
- Evidence: `results/extension/run-1/analysis.json#/discordant_pairs_ramp_q50`; `results/extension/run-1/analysis.json#/top1_informative`; `results/extension/run-1/analysis.json#/ramp_vs_q50_top1/ci90`; `results/extension/run-1/analysis.json#/verdict_top1`

## C7

At 2,000 images the smallest top-1 effect detectable at 80% power is 2.17 points, so the top-1 comparison cannot resolve a gain the size of the paper's 0.91-point held-out gain.

- Label: actual local execution
- Evidence: `results/baseline/dev-02/checks.json#/mde_80pct_power/2000/top1_points`; `BASELINE_FIDELITY.md#Reported`

## C8

The sorted table selected on development images (s = 2, e = 159) got 1,117 of 2,000 right at rate 23.48; winner minus quality 50 is -0.0295 nats, 95% interval [-0.0538, -0.0053], and -0.25 points top-1, 95% interval [-1.25, 0.75] (McNemar 53 against 58, p = 0.70).

- Label: actual local execution, separately implemented local validation
- Evidence: `results/extension/run-1/selection.json#/winner`; `results/extension-run-1-validation.json#/recomputed/top1_count/winner`; `results/extension/run-1/analysis.json#/cr_aggregate/winner`; `results/extension/run-1/analysis.json#/winner_vs_q50_logp`; `results/extension/run-1/analysis.json#/winner_vs_q50_top1`

## C9

Ramp minus winner is +0.0226 nats, 95% interval [0.0068, 0.0390], and +0.90 points top-1 (McNemar 51 against 33, p = 0.063); this pair is not matched in rate, since the winner's cohort rate is 2.2% above quality 50's.

- Label: actual local execution, separately implemented local validation
- Evidence: `results/extension/run-1/analysis.json#/ramp_vs_winner_logp`; `results/extension/run-1/analysis.json#/ramp_vs_winner_top1`; `results/extension/run-1/analysis.json#/cr_aggregate/winner`; `results/extension/run-1/analysis.json#/cr_aggregate/q50`

## C10

On the 334 selection images quality 50 got 195 right and all 8 sorted candidates in the rate band got fewer (182 to 189); the winner got 189, a gain over quality 50 of -1.80 points there and -0.25 points on the cohort.

- Label: actual local execution, separately implemented local validation
- Evidence: `results/extension/run-1/selection.json#/acc50_sel`; `results/extension/run-1/selection.json#/candidates`; `results/extension/run-1/selection.json#/n_dev_sel`; `results/extension-run-1-validation.json#/recomputed/winner_shrinkage_points`

## C11

The ramp's 64 values in shuffled order got 989 of 2,000 right at rate 21.45, 7.38 points below the standard curve interpolated between quality 55 (1,134 of 2,000, rate 21.67) and quality 60 (1,151 of 2,000, rate 20.23); 95% interval [-8.81, -5.92], so the registered prediction (upper bound below 0) holds.

- Label: actual local execution, separately implemented local validation
- Evidence: `results/extension/run-1/analysis.json#/mechanism_shuffled_vs_standard_top1`; `results/extension/run-1/analysis.json#/cr_aggregate`; `results/extension-run-1-validation.json#/recomputed/top1_count`

## C12

On 100 development images the reimplemented baseline was within tolerance on 4 of 4 conditions stated before the run: 3 of 3 uniform random tables fell below the standard curve, and quality 50 got 63 of 100 right at rate 22.05.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md#Verdict`; `results/baseline/dev-02/checks.json#/q50_top1`; `results/baseline/dev-02/checks.json#/q50_cr`; `results/baseline/dev-02/checks.json#/uniform_below_curve`

## C13

The paper reports that 48 of 52 sorted tables near rate 22 were at least as good as quality 50 (Fig. 3) and a held-out gain of 0.91 points for one sorted table (Table 1); this run differs in data (already-compressed hosted images), encoder, weights and search size (8 candidates against 4,000 tables) and does not separate those causes.

- Label: authored diagnostic
- Evidence: `BASELINE_FIDELITY.md#Reported`; `BASELINE_FIDELITY.md#Ours`; `results/extension/run-1/selection.json#/draws`

## C14

A separately implemented validator passed 78 of 78 checks and rejected 10 of 10 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/extension-run-1-validation.json#/n_checks_ok`; `results/extension-run-1-validation.json#/corruption_tests`

## C15

A clean rerun matched on 124 compared fields with 0 differences, with identical per-image JPEG sizes in 6 of 6 settings; it used the same environment, not a fresh build.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`; `results/rerun.json#/compared`; `results/rerun.json#/differences`; `results/rerun.json#/per_image`; `results/rerun.json#/environment`

## C16

The result covers one network, one set of weights and the quality-50 operating point on already-compressed ImageNetV2 images; the full development baseline, a fresh environment build, the Flickr rebuild and an ImageNet validation cross-check are unrun.

- Label: unrun
- Evidence: `PROTOCOL.md#Validation scope`; `PROTOCOL.md#Unrun`

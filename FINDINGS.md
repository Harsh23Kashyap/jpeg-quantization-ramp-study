# Findings

Paper: Li, De Sa, Sampson, "Optimizing JPEG Quantization for Classification Networks", arXiv 2003.02874v1. The authors released no code, so everything here is a reimplementation. Question tested: does one fixed table with the average shape of the paper's sorted random tables (a straight ramp along the zig-zag path) beat standard JPEG quality 50 on held-out images? The plan was registered and sealed before the run (PROTOCOL.md, results/freeze.json), with no amendments.

## Primary result

On 2,000 held-out images (ImageNetV2 MatchedFrequency, 2 per class, 1,000 classes), the ramp table minus standard quality 50 in mean true-class log-probability under ResNet50 is -0.0069 nats, 95% interval [-0.0300, 0.0161]. The registered target, a lower bound above 0, is missed. The 90% interval [-0.0264, 0.0127] lies inside the equivalence margin of plus or minus 0.04 nats, so the registered outcome is "no held-out gain from shape: ramp equivalent to quality 50". H1 is not supported.

The rate match held: aggregate compression rate 22.97 for the ramp against 22.98 for quality 50 (floor: 0.99 times quality 50). Mean true-class log-probability was -1.966 nats for the ramp and -1.960 for quality 50.

Evidence: actual local execution (results/extension/run-1/analysis.json), separately implemented local validation, clean rerun.

## Control

Quality 50, the paper's comparison point, got 1,122 of 2,000 images right (top-1) at rate 22.98; the ramp got 1,135 of 2,000. Ramp minus quality 50 is +0.65 points, 95% interval [-0.30, 1.65], McNemar 55 against 42, p = 0.22. With 97 discordant images (floor 50) the top-1 comparison counts as informative, and its registered verdict is also "no held-out gain from shape" (90% interval [-0.15, 1.50], margin plus or minus 2 points). Limit: at 2,000 images the smallest top-1 effect detectable at 80% power is 2.17 points, so this comparison cannot resolve a gain the size of the paper's 0.91-point held-out gain.

The strongest equally informed control is the sorted table selected on development images (s = 2, e = 159). It got 1,117 of 2,000 right at rate 23.48. Winner minus quality 50 is -0.0295 nats, 95% interval [-0.0538, -0.0053], and -0.25 points top-1, 95% interval [-1.25, 0.75] (McNemar 53 against 58, p = 0.70). Ramp minus winner is +0.0226 nats, 95% interval [0.0068, 0.0390], and +0.90 points top-1 (McNemar 51 against 33, p = 0.063). This pair is not matched in rate: the winner's cohort rate is 2.2% above quality 50's, so part of its deficit may come from compressing harder. The "search adds" rule (winner minus ramp above 0.04 nats) did not fire.

## Mechanism check

The ramp's 64 values in shuffled order (seed 7) got 989 of 2,000 right at rate 21.45. The standard curve interpolated between quality 55 (1,134 of 2,000, rate 21.67) and quality 60 (1,151 of 2,000, rate 20.23) is 7.38 points higher at that rate; the difference has a 95% interval of [-8.81, -5.92]. The registered prediction, an upper bound below 0, holds. This agrees with the paper's finding that uniform random (unsorted) tables fall below standard JPEG.

## What failed

- H1: the ramp did not beat quality 50 (target missed, see Primary result).
- Selection on development images: on the 334 selection images quality 50 got 195 right and all 8 sorted candidates in the rate band got fewer (182 to 189). The winner got 189, so its gain over quality 50 was -1.80 points on the selection images and -0.25 points on the cohort.
- Time estimate: the sealed run took 55.5 minutes against an estimate of about 25, on a machine shared with other jobs.

## Baseline

On 100 development images (run dev-02, 18 settings) the reimplementation was within tolerance on 4 of 4 conditions stated before the run. 3 of 3 uniform random (unsorted) tables fell below the standard curve, and quality 50 got 63 of 100 right at rate 22.05 (the paper: about 0.56 at about 22, read from Fig. 3). The paper's gain of 1 to 2 points for sorted tables over standard JPEG was not resolved at that size, as stated in advance.

## Limits and differences in setup

- Data: the hosted ImageNetV2 images are already JPEG-compressed; the paper rebuilt MatchedFrequency from the Flickr originals.
- Search size: 8 sorted candidates kept from 59 draws and chosen on 334 images, where the paper drew 4,000 sorted tables on a 2,500-image tuning set. The paper reports that 48 of 52 sorted tables near rate 22 were at least as good as quality 50 (Fig. 3) and a held-out gain of 0.91 points for one sorted table (Table 1). Here 0 of 8 candidates matched quality 50 on the selection images, and the selected table did not gain on the cohort. The setups differ in data, encoder (Pillow 12.3.0, 4:2:0 subsampling, one table for luma and chroma), weights (torchvision ResNet50 ImageNet weights) and search size; this run does not separate those causes.
- Scope: one network, one set of weights, the quality-50 operating point only. Not covered: fine-tuned networks, other quality levels, the paper's advanced searches.
- Endpoint: the primary endpoint is log-probability; the paper reports top-1. How many nats a 1-point top-1 gain corresponds to is unknown here.
- Cohort: 2 images per class; intervals come from a class-level bootstrap (10,000 resamples, seed 0).
- Validator scope: the separate validator did not check the ramp end point e = 135 as the smallest rate-matching integer (that needs re-encoding the 1,000 development images) or the seed-2026 draws and seed-7 shuffle (PROTOCOL.md does not fix the generator calls). The clean rerun gave the same values, but because it runs the same code it tests determinism only.
- Rerun environment: the clean rerun reused the same environment; a fresh build was not tested.

## Checks

- Separately implemented local validation (validate/validate_extension.py, which imports nothing from src/ or scripts/): 78 of 78 checks passed; 10 of 10 planted corruptions were rejected.
- Clean rerun (results/extension/rerun-1): matched on 124 compared fields with 0 differences. JPEG sizes were identical per image in 6 of 6 settings, and 0 of 2,000 predictions differed in each setting.

## Unrun

- Full development baseline (72 settings on 334 images): `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline.py dev-03`
- Fresh environment build and rerun: not run. The build command in environment/README.md is `cd environment && uv sync --frozen --python 3.12`.
- Flickr rebuild of the paper's data and a cross-check on the ImageNet validation set: not attempted.
- Reserved development slice (index 1, 1,000 images): untouched.

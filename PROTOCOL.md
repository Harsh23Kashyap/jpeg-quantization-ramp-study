# PROTOCOL

Extension of Li, De Sa, Sampson, "Optimizing JPEG Quantization for Classification Networks" (arXiv 2003.02874v1). Registered 2026-12-01.

## Status at registration

UNRUN; locally frozen. Sealed with `python3 -m prt seal` into `results/freeze.json`, which hashes this file, the runner, the analysis script, the source modules, the tests and `environment/uv.lock`. Before the seal only the development slice was opened (see `results/exposure-ledger.md`).

## Question

Is the gain of sorted random tables over standard JPEG explained by the average shape that sorting imposes, so that one fixed table with that shape does as well as a searched table on held-out images?

## Hypothesis

Mechanism: sorting 64 uniform draws on [s, e] and laying them along the zig-zag path gives tables whose expected profile is the line `q_k = s + (e - s)(k + 1) / 65`. At the compression rate of quality 50 this line is finer than the standard table at the first coefficients and coarser in the middle band.

H1: on the evaluation cohort, the ramp table (that line, rounded) beats standard quality 50 in mean true-class log-probability (95% interval above 0) and is equivalent to the development-selected sorted winner (90% interval of the difference inside plus or minus 0.04 nats).

Competing outcomes, decided by `scripts/analyze_extension.py`:

- shape explains: H1 holds;
- search adds: winner minus ramp above 0.04 nats (95% interval);
- no held-out gain from shape: ramp minus quality 50 inside plus or minus 0.04 nats (90% interval);
- inconclusive: none of the above.

## Data

ImageNetV2 MatchedFrequency as hosted at huggingface.co/datasets/vaishaal/ImageNetV2, revision d626240be2538720e83103a0e1178d24aca8b12c, archive sha256 f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c; 1,000 classes with 10 JPEGs each. These images are already JPEG-compressed, unlike the paper's Flickr rebuild. Each image is decoded to RGB and resized to a 256 px shorter side (Pillow bicubic, antialiased); that resized image is the "raw" input to every encoder setting.

## Evaluation cohort

Rule, fixed now: within each class, files sorted by name; the files at index 2 and 3 form the cohort, 2,000 images (2 per class, all 1,000 classes). Development slice: index 0 (1,000 images); it was used before the seal for the baseline and the power check, and the sealed runner uses it again for the selection phase. Index 1 (1,000 images) is reserved and untouched. Indices 4 to 9 (6,000 images) are not used by this protocol.

Size: the smallest cohort that clears the precision floor within the compute budget. At 2,000 images the minimum detectable effect for the primary endpoint is 0.038 nats (80% power, two-sided alpha 0.05, paired standard deviation 0.61 nats, the largest seen on the development slice). The 0.04-nat equivalence margin has about 81% power to show equivalence when the true difference is 0 (standard error 0.0136 nats).

## Methods

Pipeline (`src/jpegq.py`, `src/pipeline.py`): Pillow 12.3.0 JPEG, 4:2:0 subsampling, default Huffman tables. A custom table is used for luma and chroma. Standard JPEG is Pillow `quality=q` with the IJG luma and chroma tables. Compression rate is raw 24-bit size over JPEG size, aggregated over a set (total raw bytes over total JPEG bytes). The decoded image is center-cropped to 224 px, normalized with the ImageNet mean and standard deviation, and scored by torchvision 0.29.2 ResNet50 with the original torchvision ImageNet weights (safetensors, sha256 checked at load).

Phase A, selection, development slice only (`select` in `scripts/run_extension.py`); written to `selection.json` before any cohort image is opened:

1. Quality 50's aggregate rate `cr50` on all 1,000 development images.
2. Ramp: s = 2, and e = the smallest integer from 100 to 200 whose ramp reaches an aggregate rate of at least `cr50` on the same images.
3. Sorted candidates: draws with seed 2026, s uniform in 1 to 6, e uniform in 110 to 170, values sorted ascending along the zig-zag path; keep a draw if its development rate is in [cr50, 1.05 cr50]; stop at 8 kept or 400 draws.
4. Score quality 50 and the 8 candidates on the 334 development images whose class index is divisible by 3. Winner: highest top-1, ties broken by mean true-class log-probability.
5. Shuffled ramp: the ramp's 64 values permuted with seed 7.

Phase B, cohort: score quality 50, ramp, winner, shuffled ramp, and the two standard qualities (grid 5 to 95 in steps of 5) whose cohort rates bracket the shuffled ramp's rate.

## Control

Standard quality 50, the paper's comparison point. The strongest equally informed control is the sorted winner: it is chosen from the same sampler family, on the same development images, within the same compression-rate band, with more freedom (8 tables scored by accuracy) than the ramp (one parameter matched on rate only).

## Primary endpoint

Mean paired difference in true-class log-probability, ramp minus quality 50, over the 2,000 cohort images. Target: 95% class-clustered bootstrap interval with a lower bound above 0. Condition: the ramp's and the winner's aggregate cohort rates must each be at least 0.99 times quality 50's, otherwise the run is a failure of the rate match.

## Analysis plan

- Independent unit: the image. Clustering: class (2 images per class); intervals come from a class-level bootstrap, 10,000 resamples, seed 0, percentile method.
- Minimum detectable effect and sample size: as in Evaluation cohort (0.038 nats at 2,000). For top-1 the detectable effect at 2,000 images is 2.17 points, larger than the paper's 0.91-point held-out gain, so top-1 is a secondary measure.
- Discordant-pair floor: the top-1 comparison of ramp and quality 50 is called informative only with at least 50 discordant images.
- Equivalence margins: 0.04 nats for log-probability and 2 points for top-1, tested with 90% intervals (two one-sided tests at 5% each).
- Methods: `scripts/analyze_extension.py`; exact two-sided McNemar test for each top-1 comparison.
- Seeds: draws 2026, shuffle 7, bootstrap 0.
- Inconclusive: none of the four outcome rules in Hypothesis fires; reported as inconclusive, with the intervals.

## Secondary measures

- Top-1 differences ramp minus quality 50, winner minus quality 50, ramp minus winner, each with McNemar counts and a bootstrap interval; the same four outcome rules with the 2-point margin.
- Mechanism check: top-1 of the shuffled ramp minus the standard curve interpolated at the shuffled ramp's cohort rate. Prediction from the paper's uniform-random result: below 0, with the 95% interval upper bound below 0.
- Winner shrinkage: the winner's top-1 gain over quality 50 on the 334 selection images against its gain on the cohort.
- Aggregate compression rate of every setting on the cohort.

## Costs

Image-settings scored by ResNet50: 9 x 334 = 3,006 in phase A and at most 6 x 2,000 = 12,000 in phase B. At the 10 images per second measured on 2026-12-01 under load, that is about 25 minutes. Encode-only steps (rate matching, candidate filtering, the 19-quality grid on the cohort) add about 110,000 encodes, not timed as a block. Memory: about 1.2 GB for the prepared images. No network, no GPU.

## Rerun tolerance

Same machine and lockfile: identical selection (same tables), identical aggregate rates (the encoder is deterministic), per-setting top-1 within 0.001 (2 images of 2,000) and mean log-probability within 0.001 nats, to allow for nondeterministic CPU kernels near ties.

## Failure handling

- Crash or timeout: keep the run directory and logs, write `AMENDMENT-<n>.md`, rerun into a new run directory. Never overwrite; the runner refuses an existing directory.
- Seal broken: the runner refuses to start; any change to sealed files needs an amendment and a new seal under a new label.
- Fewer than 1 candidate in the rate band after 400 draws: stop after `selection.json` and report.
- Rate match broken on the cohort: report as a failure, no retuning on cohort images.

## Validation scope

Covers one reimplementation of the paper's setting on the hosted, already-compressed ImageNetV2 images, one network and one set of weights, 4:2:0 subsampling, one table shared by luma and chroma, and the quality-50 operating point only. It does not cover the Flickr originals, the ImageNet validation set, other quality levels, other networks, fine-tuned networks, or the paper's advanced searches.

## Unrun

- Extension run: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 -c "import sys; sys.path.insert(0, '<workspace>/toolkit'); from prt import integrity; P = '.'; r = integrity.run_with_receipt([P + '/environment/.venv/bin/python', P + '/scripts/run_extension.py', 'run-1'], P + '/results/receipts/extension-run-1.json.gz', cwd=P, timeout=5400, inputs=[P + '/PROTOCOL.md', P + '/scripts/run_extension.py', P + '/src/pipeline.py', P + '/src/jpegq.py', P + '/environment/uv.lock']); print(r['returncode'], r['seconds']); sys.exit(r['returncode'] if r['returncode'] is not None else 124)"`
- Analysis: `cd . && environment/.venv/bin/python scripts/analyze_extension.py run-1`, then write `results/extension-run.json`.
- The full development baseline (72 settings on 334 images): `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline.py dev-03`.
- The Flickr rebuild of the paper's data and the ImageNet validation cross-check: not attempted.

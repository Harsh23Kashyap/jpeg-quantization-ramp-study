# BASELINE_FIDELITY

Sections Reported, Ours and Tolerance were written on 2026-12-01 before the baseline ran. Verdict was added after the run.

The authors released no code, outputs, logs or tables, so the baseline is a reimplementation run on a development slice, not a replay.

## Reported

Paper: Li, De Sa, Sampson, "Optimizing JPEG Quantization for Classification Networks", arXiv 2003.02874v1.

- Fig. 2 and Sec. 4.2 (page 4): tuning set of 2,500 images (500 classes, 5 images each) from a MatchedFrequency set rebuilt from the Flickr originals. ResNet50 top-1 against compression rate for 4,000 sorted random tables, 1,000 uniform random tables and the standard table at quality 10 to 100 in steps of 5 (19 settings). No uniform random table beats standard JPEG. The sorted random Pareto frontier is 1% to 2% higher in top-1 at the same compression rate for quality 15 to 90. Near quality 50 (compression rate about 22) the closest sorted random point gains 1.5% top-1 and 12.9% compression rate.
- Fig. 3 (page 4): of 52 sorted random tables with compression rate in (22, 22.2), 48 are at least as good as quality 50 and 45 are better. The accuracy axis runs from 0.545 to 0.575, so quality 50 sits near 0.56 (read from the plot, approximate).
- Table 1 (page 6), held-out check: one sorted random table against quality 50, mean top-1 gain 0.91% on MatchedFrequency (100 resampled sets of 700 classes with 4 images each).

## Ours

| Setting | Paper | Ours |
|---|---|---|
| Images | Flickr originals of MatchedFrequency, downsized; 2,500-image tuning set | hosted MatchedFrequency JPEGs (Hugging Face vaishaal/ImageNetV2, revision d626240), already JPEG-compressed; development slice = the first file by name in each class whose index is divisible by 3, 334 images |
| Raw image before compression | downsized original, size and filter not given | hosted JPEG decoded to RGB, shorter side resized to 256 px (Pillow bicubic, antialiased) |
| Model | "ResNet50 as implemented in PyTorch", weights not given | torchvision 0.29.2 ResNet50 with the original torchvision ImageNet weights, safetensors from timm/resnet50.tv_in1k (revision 78f3ecf, sha256 5d061a3c...1189888) |
| Network input | not given | 224 px center crop of the decoded image, ImageNet mean and std |
| Encoder | quality factor per LuaDist/libjpeg; chroma handling not given | Pillow 12.3.0, 4:2:0 subsampling, default Huffman tables; a custom table is used for luma and chroma; standard JPEG is Pillow `quality=q` (IJG luma and chroma tables, scaled) |
| Sorted random ranges | [s, e] with 1 <= s < e <= 255, values not given | s uniform in 1 to 20, e uniform in 40 to 200; values sorted ascending and laid out in zig-zag order, so the DC entry is the smallest, as in the standard table |
| Table counts | 4,000 sorted, 1,000 uniform, 19 standard | 30 sorted, 10 uniform (same range draws, unsorted), 19 standard, plus 13 ramp tables for the extension design |
| Compression rate | raw bitmap size over JPEG size | the same per image; aggregate over the slice (total raw bytes over total JPEG bytes) is used for matching, the per-image mean is also recorded |

Interpretation note: the paper's Sec. 4.1 says the upper left of the standard table is large and the lower right small, which is the reverse of the Annex K values (16 at DC, 99 to 121 at the high frequencies). We follow the sentence that sorting should "preserve this ordering" of the standard table and sort ascending along the zig-zag path.

## Tolerance

Stated before the run. At 334 images, one top-1 value has a binomial standard error near 2.7 points, so the dev slice cannot resolve a 1 to 2 point gain and gain size is not a pass condition here. Pass conditions:

1. Uniform ordering: at least 9 of 10 uniform random tables fall below the standard curve, meaning their top-1 is lower than the standard top-1 linearly interpolated at their aggregate compression rate.
2. Sorted near quality 50: among sorted tables whose aggregate compression rate is within 15% of quality 50's, the median top-1 difference against the interpolated standard curve is at least 0.
3. Standard curve shape: Spearman correlation between quality and top-1 over the 19 standard settings is at least 0.8.
4. Level: quality 50 top-1 within 0.10 of the paper's value near 0.56, that is in [0.46, 0.66]. Outside this band the setting difference (hosted images, weights, crop) is recorded as a discrepancy, not fixed by tuning.
5. Time: one setting on the slice is timed so that the evaluation cohort can be sized to the compute budget.

### Change before the second run (written before dev-02 ran)

Run dev-01 (the plan above, 72 settings on 334 images) was stopped after 3 settings: they took 52.8 s, 76.7 s and 59.9 s while the machine's load average was 87 from other jobs, so the plan needed about an hour. Its partial log is kept in `results/baseline/dev-01/`. Run dev-02 uses a smaller plan: the development images whose class index is divisible by 10 (100 images), standard quality 20 to 80 in steps of 10 (7 settings), 6 sorted and 3 uniform tables with s in 1 to 6 and e in 110 to 170 (draws aimed at the quality-50 compression rate, which an encode-only check on these 100 images put at 22.05), and the ramps (2, 140) and (4, 120). The pass conditions keep their form with these counts: at least 2 of 3 uniform tables below the standard curve; median sorted difference near quality 50 at least 0; Spearman correlation over the 7 standard settings at least 0.8; quality 50 top-1 in [0.46, 0.66]. At 100 images one top-1 value has a standard error near 5 points.

## Verdict

Added after run dev-02 finished on 2026-12-01 (evidence: actual local execution, development slice only). Files: `results/baseline/dev-02/` (settings.jsonl, preds.npz, meta.json, checks.json from `scripts/power_check.py`), log `results/baseline-dev-02.log`.

| Condition | Result | Pass |
|---|---|---|
| 1. Uniform tables below the standard curve | 3 of 3: top-1 0.46, 0.41 and 0.49 at compression rates 21.1, 17.9 and 22.2, against 0.62 to 0.63 on the interpolated standard curve | yes |
| 2. Sorted tables near quality 50 | 5 tables within 15% of quality 50's rate; median top-1 difference against the curve +0.001 (individual values from -0.038 to +0.010) | yes, at the noise floor |
| 3. Standard curve shape | Spearman 0.89 over 7 settings (top-1 0.51 at quality 20 to 0.67 at quality 80; quality 60 at 0.61 sits below quality 50 at 0.63) | yes |
| 4. Level | quality 50: top-1 0.63 (63 of 100) at compression rate 22.05; the paper has about 0.56 at about 22 | yes |
| 5. Time | median 10.2 s per setting on 100 images (about 10 images per second), 194 s for the run, machine load average 42 to 87 from other jobs | recorded |

Within tolerance on all four stated conditions. The large ordering (uniform tables far below standard JPEG) reproduces. The small ordering (sorted tables 1 to 2 points above standard) is not resolved at 100 images, as stated before the run; the sorted median sits at the curve. The compression rate of quality 50 on our images (22.05) matches the paper's "approximately 22".

Discriminating power (from `checks.json`): against quality 50, tables near its rate disagree on 8% to 12% of images and the paired difference in true-class log-probability has a standard deviation of 0.41 to 0.61 nats. With the largest of each, the minimum detectable effect at 80% power and two-sided alpha 0.05 is 2.17 top-1 points at 2,000 images and 1.09 points at 8,000 (the whole evaluation pool). The paper's held-out gain (0.91 points, Table 1) is below that at every cohort size available here, so a top-1 primary endpoint cannot resolve it. The design was changed before the seal: the primary endpoint is the paired mean true-class log-probability, whose minimum detectable effect is 0.038 nats at 2,000 images; top-1 stays as a secondary measure with its detectable effect stated. How many nats a 1-point top-1 gain corresponds to is unknown here.

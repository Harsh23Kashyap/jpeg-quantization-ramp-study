# GAP

Paper: Li, De Sa, Sampson, "Optimizing JPEG Quantization for Classification Networks", ReCoML 2020, arXiv 2003.02874v1. Quick depth: no literature search beyond the paper and its reference list.

## Demonstrated

- On a 2,500-image tuning set (500 classes, 5 images each) rebuilt from the Flickr originals of ImageNetV2 MatchedFrequency, tables made by sorting 64 random integers and laying them along the zig-zag path give ResNet50 1% to 2% higher top-1 than the standard table at the same compression rate, for standard quality 15 to 90 (Fig. 2, 4,000 sorted tables, 1,000 uniform random tables, 19 standard settings). No uniform random table beats the standard table.
- Near quality 50 (compression rate about 22): 48 of 52 sorted tables in the compression-rate band (22, 22.2) are at least as accurate as quality 50 and 45 are more accurate (Fig. 3).
- Bounded random search, Bayesian optimization and an OpenTuner ensemble reach gains up to 2.5% on the tuning set (Figs. 5 and 6), but after cross-validation they show no advantage over sorted random search (Figs. 7 to 9).
- Held-out check (Table 1): one table per method against quality 50, 100 resampled sets of 700 classes with 4 images each, Student's t-test. Sorted random gains 0.91% top-1 on MatchedFrequency and 1.16% on the ImageNet validation set.
- Assumptions: a fixed pretrained ResNet50 trained on standard-JPEG ImageNet; downsized Flickr images stand in for raw pixels; one task (classification) and one network.

## Reproducible here

- Encoder: Pillow 12.3.0 writes a custom table exactly as given (the DQT segment read back from the file equals the input table, and one table is used for all three components with 4:2:0 subsampling). Evidence: actual local execution, 2026-12-01.
- Model: torchvision ResNet50 with the original torchvision ImageNet weights, loaded from safetensors.
- Data: the hosted ImageNetV2 MatchedFrequency set, 10,000 JPEGs, archive sha256 f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c. These are already JPEG-compressed, unlike the paper's rebuilt originals. We resize each to a 256 px shorter side before compression, which breaks the old 8x8 block grid but does not restore lost detail.
- Not reproducible here: the Flickr rebuild (availability unchecked, unrun), the ImageNet validation cross-check (needs ImageNet access), and the full 4,000-table sweep (the paper reports about 3 minutes per trial; our time per setting is in BASELINE_FIDELITY.md).

## Weakness

1. Selection on the tuning images. Fig. 2's frontier is picked from thousands of tables on the same 2,500 images it is scored on. The shrinkage after cross-validation (to at most 1.5% on MatchedFrequency and TopImages, and 1% on ImageNet) fits this.
2. No mechanism. The paper shows that sorted tables help and uniform ones do not, but not which property of a sorted table matters. Sorting 64 uniform draws gives an expected profile that is a straight line along the zig-zag index (the expected order statistics). Against the standard quality-50 table at the same compression rate, that line is finer at the first few coefficients and coarser in the middle band. Whether this average shape carries the gain, or the search finds something more specific, is not tested.
3. Missing details: chroma handling, the [s, e] ranges, the weights, the resize and crop. Sec. 4.1 also calls the upper left of the standard table "large", the reverse of the Annex K values; we sort ascending to keep the standard table's ordering.
4. Table 1 evaluates one table per method by resampling images. It reports a mean gain and a p-value but no paired interval and no margin for calling a tie.

## Prior work

- DeepN-JPEG (Liu et al., 2018), discussed in the paper's Sec. 2.2: a table designed for DNNs from frequency-band statistics, with few parameters, tuned and tested on ImageNet without cross-dataset validation. It is the closest prior idea to a fixed, shaped table. Its band values are not reproduced here.
- The paper itself does the held-out check for selected tables (Table 1, Figs. 7 to 9). It does not test a fixed table with the average sorted-random shape, and it does not compare a no-search table against the search winner on the same held-out images.
- Later work: not searched (quick depth).

## Outcomes

- Useful, shape explains the gain: on the evaluation cohort (disjoint from the development slice used to fix every table), the ramp table at a compression rate at least that of quality 50 beats quality 50, 95% interval above 0, and lies within 0.5 points of the development-selected sorted winner.
- Useful, search adds something: the sorted winner beats the ramp by more than 0.5 points, interval excluding the margin.
- Tie: the ramp and quality 50 are within 0.5 points of each other (equivalence shown), so the shape gives no held-out gain in this setting.
- Failure or inconclusive: intervals too wide to separate these cases at the cohort size, or a compression-rate match that breaks on the cohort (a candidate's aggregate rate more than 1% below quality 50's).

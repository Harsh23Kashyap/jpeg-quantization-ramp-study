# SUBSTANCE

## What an expert learns

On 2,000 held-out ImageNetV2 images scored by torchvision ResNet50, one straight-ramp quantization table matched in compression rate to JPEG quality 50 is equivalent to quality 50 in mean true-class log-probability (-0.0069 nats, 90% interval [-0.0264, 0.0127], margin 0.04), so in this setup the average shape that sorting imposes gives no held-out gain on its own.

## Strongest objection

This setup never showed the gain that the ramp was meant to explain. The search was small (8 candidates from 59 draws, chosen on 334 images, against the paper's 4,000 tables on 2,500 images), the hosted images were already JPEG-compressed, and 0 of 8 candidates matched quality 50 on the selection images; the selected table got 1,117 of 2,000 right against 1,122 for quality 50. A null for the ramp where the sorted-table gain itself did not appear says little about whether shape explains the paper's gain on the Flickr originals. Top-1 at 2,000 images also cannot resolve the paper's 0.91-point held-out gain (detectable effect 2.17 points).

## Auditor verdict

Accept (auditor stage, 2026-12-01). The claims trace to the raw outputs (16 of 16, 54 of 54 evidence pointers), the registered equivalence result was validated separately and matched a clean rerun, and the shuffled-ramp control behaved as predicted. The objection above stands and is stated beside the result: this null comes from a setup where the sorted-table gain did not appear, and its top-1 interval [-0.30, 1.65] still contains the paper's 0.91 points. Re-checked the same day after AMENDMENT-1, which changes only where later runs read their input files: no claim, result or site number changed, and the verdict stays accept.

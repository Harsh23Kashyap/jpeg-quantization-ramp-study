# SELECTION

Checked 2026-12-01. Rule for this package: shortlist at most 2 candidates, take the first that passes the feasibility gate, and look at up to 2 more only if both fail. Candidates 1 and 2 are the two Calyx papers named in the intake record, and both fail. Candidate 3 passes with conditions, so no fourth candidate was examined.

Feasibility gate: CPU-only Apple laptop (Apple M4 Pro, 14 cores, 48 GB memory), free tools installed with pip or npm, public data, a primary experiment under 30 minutes on the CPU at a scale where the effect still shows, no FPGA toolchain, no compile-from-source build.

Substance scores are my judgment, on scientific value (out of 30), centrality to the professor's work (25), headroom (20), scale invariance (15), and application and fit (10).

## Candidate 1: From PyTorch to Calyx: An Open-Source Compiler Toolchain for ML Accelerators

- Venue and year: arXiv 2512.06177v1 (5 pages, 3 figures), 5 Dec 2025. The research page lists it at two 2026 workshops, C4ML and AccML.
- Authors: Jiahan Xie (University of California, Santa Cruz), Evan Williams (Cornell University), Adrian Sampson (Cornell University). Sampson is author 3 of 3. Affiliations are from the PDF first page.
- Open access: https://arxiv.org/abs/2512.06177v1
- Code: the toolchain combines Allo, Calyx and CIRCT. Calyx LICENSE read: MIT License, "Copyright 2019 Cornell University" (https://github.com/calyxir/calyx, HEAD e1bca4bf6779ccc98b5099f9a2284ca3b0bef637). The PDF text has no repository link for the paper's own memory-partitioning passes. I did not read the Allo or CIRCT licenses because the gate had already failed.
- Data: PyTorch model definitions; no dataset.
- Gate: authorship pass; access pass; artifact partial (no paper-specific repository found); data pass; compute fit fail; scale fail. The Calyx README installs the compiler with `cargo install calyx`, which builds from source. The evaluation compares against Xilinx Vitis HLS, a closed FPGA toolchain, and its latency and resource numbers come from FPGA tools.
- Substance: scientific value 18, centrality 23, headroom 12, scale invariance 5, application and fit 9. Total 67 of 100.
- Result: fails the gate.

## Candidate 2: Unifying Static and Dynamic Intermediate Languages for Accelerator Generators

- Venue and year: OOPSLA 2024 (DOI 10.1145/3689790); arXiv 2312.16300v1 (13 pages), 26 Dec 2023. The research page marks the paper "Artifact evaluated!".
- Authors: Caleb Kim, Pai Li, Anshuman Mohan, Andrew Butt, Adrian Sampson, Rachit Nigam. Sampson is author 5 of 6, with Cornell University as his affiliation on the PDF first page.
- Open access: https://arxiv.org/abs/2312.16300v1
- Code: Piezo is implemented as an extension of the Calyx compiler (MIT License, read as above).
- Data: generated hardware designs (an MLIR frontend, a systolic array generator, a packet-scheduling generator); no external dataset.
- Gate: authorship pass; access pass; artifact pass; data pass; compute fit fail; scale fail. The paper's experimental setup uses Verilator v5.006 for cycle counts and Vivado 2020.2 for synthesis. Calyx needs `cargo install calyx`, a compile-from-source build, and the resource results need an FPGA toolchain.
- Substance: scientific value 26, centrality 24, headroom 13, scale invariance 6, application and fit 9. Total 78 of 100.
- Result: fails the gate.

## Candidate 3: Optimizing JPEG Quantization for Classification Networks

- Venue and year: ReCoML 2020 workshop at MLSys 2020; arXiv 2003.02874v1 (7 pages), 5 Mar 2020.
- Authors: Zhijing Li, Christopher De Sa, Adrian Sampson, all Cornell University per the PDF first page. Sampson is author 3 of 3. His research page lists the paper with a local PDF (https://www.cs.cornell.edu/~asampson/media/papers/deepjpeg-recoml2020.pdf).
- Open access: https://arxiv.org/abs/2003.02874v1, under the arXiv non-exclusive distribution license, so the PDF is not redistributed.
- Code: no released code found. The PDF text has no repository link and neither does the research page entry. The paper describes the method in enough detail to rebuild it with pip packages: sample 64 random integers in a range, sort them, fill an 8x8 quantization table in zig-zag order, JPEG-encode the images with that table, then score ResNet50 top-1 accuracy and the compression rate (raw bitmap size over JPEG size). Packages: Pillow (MIT-CMU License, LICENSE read, HEAD 27c7ab1ae833f27c1f902a358c08aee0dfcc7b11), torchvision (BSD 3-Clause License, LICENSE read, HEAD 4174d08e42fb04453a373a1208bb086913347adf) and PyTorch (license not read yet).
- Data: ImageNetV2. Code under the MIT License (LICENSE read, https://github.com/modestyachts/ImageNetV2, HEAD 0b0c3fe89058e4c7ee2348938b3f4f706a931bf3). The Hugging Face copy (vaishaal/ImageNetV2, revision d626240be2538720e83103a0e1178d24aca8b12c) carries an MIT license tag; its MatchedFrequency archive is 1,264,079,360 bytes. The paper rebuilt a high-resolution set from the original Flickr images (average 1933x1592 pixels) and downsized them itself. The hosted archives hold the downsized images, which are already JPEG-compressed. I have not checked whether the Flickr originals can still be downloaded (unrun). The ImageNet validation cross-check (Fig. 9) needs ImageNet access and is out of scope.
- Gate: authorship pass; access pass; artifact fail as released code but pass as a reimplementation with pip packages; data pass, with the caveat that the hosted images are already compressed; compute fit and scale conditional. The paper reports about 3 minutes per trial (compress the 2,500-image tuning set and measure accuracy) on two Intel Xeon E5-2620 v4 CPUs, and its Fig. 2 uses 4,000 sorted random tables, 1,000 uniform random tables and 19 standard quality settings. At 3 minutes per trial, a 30-minute run allows 10 trials, so the run needs fewer images per trial or a smaller table count. The accuracy gain is 1% to 2% top-1. The binomial standard error of one accuracy near 0.56 on 2,500 images is about 1.0 point, so at that size the accuracy gain is near the noise for a single comparison; the compression-rate gain at equal accuracy (10% to 200%) is larger. Time per trial on this laptop is unmeasured (unrun).
- Substance: scientific value 15, centrality 10, headroom 15, scale invariance 10, application and fit 6. Total 56 of 100.
- Result: passes the gate, conditional on the time per trial measured in the next stage.

## Chosen paper

Chosen paper: Optimizing JPEG Quantization for Classification Networks (Zhijing Li, Christopher De Sa, Adrian Sampson; ReCoML 2020; arXiv 2003.02874v1).

Why it won: it is the first of the 3 candidates that passes the gate. Candidates 1 and 2 score higher on substance (67 and 78 of 100, against 56) and sit closer to his current Calyx work, but both need the Calyx compiler built from source and an FPGA toolchain for their main results. Candidate 3 needs only pip packages, public data and CPU inference with a pretrained ResNet50. Its weaknesses are no released code, a 7-page workshop format, a small accuracy effect, and data that must be rebuilt from Flickr originals for full fidelity.

# SOURCES

All fetched on 2026-12-01. For repositories, "HEAD" is the commit that `git ls-remote` reported for the default branch at fetch time.

## Professor pages

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Homepage | https://www.cs.cornell.edu/~asampson/ | fetched 2026-12-01 | not stated | title, department, group |
| Contact page | https://www.cs.cornell.edu/~asampson/contact.html | fetched 2026-12-01 | not stated | email and contact instructions |
| Research page | https://www.cs.cornell.edu/~asampson/research.html | fetched 2026-12-01 | not stated | venues, artifact badge, local PDF link for the chosen paper |
| arXiv author query | http://export.arxiv.org/api/query?search_query=au:%22Adrian%20Sampson%22 | 19 entries returned | arXiv API metadata | candidate list, author order, dates, abstracts |

## Papers

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Li, De Sa, Sampson, "Optimizing JPEG Quantization for Classification Networks", ReCoML 2020 | https://arxiv.org/abs/2003.02874v1 | arXiv v1, PDF sha256 d2945ef61641ba826162e0e329f1d1ddac0a2486571ab32f7d03821598f9634a | arXiv non-exclusive distribution license 1.0 | chosen paper, read in full (7 of 7 pages) |
| Xie, Williams, Sampson, "From PyTorch to Calyx: An Open-Source Compiler Toolchain for ML Accelerators" | https://arxiv.org/abs/2512.06177v1 | arXiv v1 | not checked | candidate 1: first page and a text search for tools |
| Kim, Li, Mohan, Butt, Sampson, Nigam, "Unifying Static and Dynamic Intermediate Languages for Accelerator Generators", OOPSLA 2024 | https://arxiv.org/abs/2312.16300v1 | arXiv v1; DOI 10.1145/3689790 | not checked | candidate 2: first page and a text search for tools |

## Code and data

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Calyx | https://github.com/calyxir/calyx | HEAD e1bca4bf6779ccc98b5099f9a2284ca3b0bef637 | MIT (LICENSE read) | install method (`cargo install calyx`) for candidates 1 and 2 |
| ImageNetV2 code | https://github.com/modestyachts/ImageNetV2 | HEAD 0b0c3fe89058e4c7ee2348938b3f4f706a931bf3 | MIT (LICENSE read) | dataset description, Flickr provenance, download location |
| ImageNetV2 test sets | https://huggingface.co/datasets/vaishaal/ImageNetV2 | revision d626240be2538720e83103a0e1178d24aca8b12c | MIT (dataset card tag) | archive names and sizes (MatchedFrequency 1,264,079,360 bytes) |
| torchvision | https://github.com/pytorch/vision | HEAD 4174d08e42fb04453a373a1208bb086913347adf | BSD 3-Clause (LICENSE read) | ResNet50 implementation for the planned reimplementation |
| Pillow | https://github.com/python-pillow/Pillow | HEAD 27c7ab1ae833f27c1f902a358c08aee0dfcc7b11 | MIT-CMU (LICENSE read) | JPEG encoding with custom quantization tables for the planned reimplementation |

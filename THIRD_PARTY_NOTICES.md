# Third-party notices

This file covers the website and its design review. The study code's dependencies are pinned in environment/uv.lock, and their licenses, with the data and model licenses, are listed in DATA_AND_LICENSES.md. Apart from Vite's module preload helper in the built site (Build tools, below), no third-party source code is copied into this repository.

## Unslop (design review method)

- Work: Unslop, by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop).
- Version read: commit 620163e of the Unslop source (skills/unslop/SKILL.md and skills/unslop/references/signs.md).
- License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/
- How it is used: as a checklist. website/UNSLOP_REVIEW.md walks its sign groups (surfaces and color, type, icons, spacing, copy, components, landing pages and heroes, visuals, motion, template look) over this site. Sign names in that file are paraphrased from signs.md. No Unslop code or page text is copied into the site.
- Changes: the checklist was applied as written; nothing in Unslop was modified.
- Disclaimer: Unslop is provided as is by its author, under the warranty disclaimer in Section 5 of CC BY 4.0.

## Build tools

- Vite (MIT License, Copyright (c) 2019-present, VoidZero Inc. and Vite contributors; version 7.3.8): builds website/dist. The built JavaScript includes Vite's module preload helper. Full license text: website/node_modules/vite/LICENSE.md.
- TypeScript (Apache License 2.0, author Microsoft Corp. per its package.json; version 5.9.3): used at build time only; none of its code is in website/dist.

## Standard JPEG tables

- The luminance table is ITU-T Recommendation T.81 (1992), Annex K, Table K.1. website/build/project_data.py scales it with the quality formula used by IJG libjpeg (jcparam.c, jpeg_quality_scaling). The formula is written fresh in that file; no IJG source is copied.

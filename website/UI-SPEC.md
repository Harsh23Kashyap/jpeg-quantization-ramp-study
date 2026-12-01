# UI-SPEC: JPEG quantization tables study site

Written before the site code, 1 Dec 2026.

## Audience and job

Reader: Adrian Sampson or a student in his group, who knows JPEG and the paper, and reads for two minutes. Job of the page: say in the first screen what the paper showed and what our extension found, then let the reader pick any of the 6 tables we scored on the 2,000-image cohort, see its 8 by 8 step grid, compare it with another table, and export a comparison record that `tools/check_export.py` accepts.

## Direction

- Product: an independent check of one idea from the paper, shown as the tables themselves.
- Character: exact, granular, quiet.
- World: the JPEG standard's own pages. ITU-T T.81 prints the luminance table as an 8 by 8 block of integers and draws the zig-zag scan as a line through the block. The page lives near that: a printed specification table, graph-paper cells, one drawn path.
- Moment: the 8 by 8 step grid with the zig-zag path threaded through it. Everything else is text, hairlines and one chart.
- Signature: the zig-zag path in luma green, drawn only through a quantization table and as the selection mark in the chart.

## Type pairing

- Headings: Baskerville 400 (macOS system face; fallback Georgia, serif). A specification-table serif, used large and rarely.
- Text, labels and controls: Seravek 400 and 500 (fallback Gill Sans, Calibri, sans-serif).
- Figures, table ids and the 8 by 8 values in the export: PT Mono 400 (fallback ui-monospace, Menlo), tabular figures.
- Scale (rem, base 1 = 16px): 0.875, 1, 1.25, 1.563, 2.441 (h1 on wide screens, 1.953 on phones). Weights 400 and 500 only. Sentence case everywhere, no tracked uppercase.

## Palette and contrast

Neutral ramp tinted a little toward green-grey paper. One accent, `#278660` luma green: JFIF computes luma as 0.299 R + 0.587 G + 0.114 B, so green carries the largest share of the channel these tables quantize. Measured ratios are in `palette.json` and checked by `python3 -m prt contrast`.

| Role | Light | Dark |
|---|---|---|
| Page | `#f6f7f4` | `#141816` |
| Raised surface | `#ffffff` | `#1c211e` |
| Primary text | `#1b201d` | `#e7ebe8` |
| Secondary text | `#454e49` | `#b8c0bb` |
| Muted text | `#59625d` | `#98a29c` |
| Accent (lines, marks) | `#278660` | `#57c193` |
| Accent ink (links, button fill) | `#1c6648` | `#7fd4ad` |
| Hairline | text at 12% | text at 16% |

Grid cells: step size mapped to ink on one fixed scale for every table (0 to 160), so a darker cell is a coarser step in light mode and a brighter cell is a coarser step in dark mode. The path runs over a page-colored halo so it reads over any cell.

## Spacing

4px grid. Steps used: 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 16, between groups 24 to 32, between sections 64. Cards and panels pad 20 or 24. Radius: controls 8, panels 12, grid cells 2.

## Layout archetype

Specification sheet split. First screen: question, the paper's result, our finding with its control and one action on the left; the saved ramp table as a step grid on the right. Then the paper half beside our half under setting-named headings. Then one table bench: table list, step grid with scan playback, evidence sheet, compare picker, export, and one measured chart (compression rate against top-1 for the 6 tables). Then closed disclosures for application, extension, reproduction, methods and limits, evidence, sources and licenses. At 40rem and below everything stacks in reading order.

## Signature visualisation

The 8 by 8 table drawn as cells shaded by step size, with the zig-zag scan path through the 64 cell centers. For the ramp and the sorted winner the shading darkens steadily along the path; for the shuffled ramp the same 64 values jump around the path. That contrast is the paper's sorted-against-uniform result drawn in one picture. No numerals sit in the cells; exact values go into the export.

## Control states

Radio rows for tables: idle, hover (surface step), focus (3px accent-ink ring), checked (accent bar on the left edge and medium weight). Select for the compare table: idle, focus, disabled option for the selected table itself. Buttons: primary filled accent ink with white text, secondary hairline. Loading: status line with `aria-busy`. Error: one sentence and a Retry button. Empty compare: a sentence saying no paired test was registered for that pair.

## Motion

One user-started playback: Trace the scan draws the path cell by cell through the 64 positions, about 4 seconds, with Pause and Reset. It stops when the tab is hidden. Under reduced motion the play control is hidden and the full path is drawn at once. No entrance animation, no hover movement. Color transitions 120ms ease-out.

## Copy tone

Plain statements with denominators. Each number on the page comes from a claim in `claims.json`. Headings name their setting (paper, our reproduction, our extension). The difference from the paper's searched-table result sits in the study section and is described as a difference in setup.

## References used

1. ITU-T Recommendation T.81 (1992), Annex K, Table K.1 and Figure 5 (zig-zag sequence): the step grid layout and the path drawn through it.
2. Li, De Sa and Sampson, arXiv 2003.02874v1, Fig. 3 (compression rate against accuracy for many tables): the form of the single chart, rate on the x axis with the standard JPEG curve as a line.
3. IJG libjpeg `jpeg_quality_scaling` (jcparam.c): the standard tables for qualities 50, 55 and 60, which the site recomputes and the projection check compares with the code that ran.
4. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): quiet chrome with one rich element, sentence case, one accent per chart.
5. JFIF 1.02 luma weights: the accent hue.

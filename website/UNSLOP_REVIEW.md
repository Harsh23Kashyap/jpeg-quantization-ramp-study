# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e; credit in ../THIRD_PARTY_NOTICES.md), every group in its signs list. Mode: polish. The site was built from UI-SPEC.md and the audit found a few signs, not heavy slop, so the palette, type, layout and signature stayed.

## Screens looked at (3 of the 3 allowed)

1. qa/screenshots/desktop-home.png from QA run 1 (before the fixes), viewed as a two-column composite, qa/review/desktop-home-2col.png.
2. qa/screenshots/tablet-text-200.png from QA run 2, viewed as a five-column composite.
3. qa/screenshots/phone-text-250.png from QA run 2, viewed as an eight-column composite.

## QA runs

- Run 1, from the interrupted session (qa/history/qa-report-2026-12-01T15-40-35-657Z.json): 40 passed, 3 failed. The status line was squeezed at tablet 200% and phone 250% text, and the page overflowed at phone 250% text (599 px page in a 390 px viewport). The 20:45 build left by that session already fixed all three: a probe on it found 0 overflowing elements and no squeezed status line.
- Run 2, this session (qa/history/qa-report-2026-12-01T15-46-24-464Z.json): 43 passed, 0 failed.
- Run 3, after the fixes below (qa/qa-report.json): 43 passed, 0 failed.

## Signs found and fixed

| Group | Sign | Where | Fix |
|---|---|---|---|
| Type | Automatic hyphenation on wide screens split words such as "McNe-mar", "equiva-lent" and "already-com-pressed" | Study half and compare verdict, desktop | `hyphens: manual` at 64rem and wider; phones and enlarged text keep automatic hyphenation from base.css |
| Type | Figures in PT Mono inside sentences in the text face, two formats on one line | Lead paragraphs, run 1 screenshot | Already moved to the text face with tabular figures in the 20:45 build; run 2 screenshots show one face |
| Components | Chart labels stayed at their default size while page text doubled | Rate against top-1 chart at 200% and 250% text | Chart minimum width changed from 600 px to 40rem, so the whole chart grows with the text and scrolls inside its named region. Height of one two-line point label: 43.4 px on desktop, 62 px at tablet 200%, 77 px at phone 250% |
| Copy | A colon reveal, "Order matters: ..." | Mechanism check paragraph | "The same 64 values lose accuracy when they are not in sorted order." |
| Copy | The saved example caption gave a count without naming the image set | First-screen figure caption | "1,135 of the 2,000 held-out images" |

## Groups with no sign

- Surfaces and color: one green-grey neutral ramp and one accent, used on the scan path, the selected chart point, the selected table's edge bar and the primary button. No gradients, glows, blobs or neon borders. Hairlines are text at 12% (light) and 16% (dark), above the 6 to 10% the list suggests; they read as quiet lines in the screenshots, so they stayed.
- Icons: none. Disclosure chevrons are CSS borders. No emoji.
- Spacing: 4 px steps, one row height in the table list. The paper half leaves space below its text in a full-page desktop capture because it is sticky at 64rem and wider and stays beside the longer study half while the reader scrolls.
- Landing and hero: text beside the step grid at 60rem and wider, one primary action and one text link, no badge and no social proof.
- Visuals: one rich element, the 8 by 8 step grid with the zig-zag path, shown as the saved example and again in the bench.
- Motion: one user-started, finite trace with pause and reset, hidden under reduced motion and paused on hidden tabs (QA checks pass). Color transitions of 120 ms and a 0.98 press scale on buttons.
- Template look: Baskerville, Seravek and PT Mono on a paper ramp, laid out like the printed table in ITU-T T.81.

## Enlarged-text screenshots

- tablet-text-200.png: one column from the masthead to the footer, nothing clipped, overlapped or squeezed in the run 2 file (768 by 15,172 px). Run 3 changed only the chart's minimum width; its file is 768 by 15,505 px, under the 16,384 px capture limit.
- phone-text-250.png: the page is 35,263 px tall at 390 px and 250% text. Chromium's full-page capture repeats the top of the page below 16,384 px, so the file shows the masthead again at that height; the page itself does not repeat. The part I read (the first 16,384 px) is one column with words wrapping and no overflow. The QA overflow and narrow-column checks measure the live page and pass. qa/review/phone-text-250-part-1.png to part-3.png capture the same state in 3 clips of at most 12,000 px; parts 2 and 3 do not begin with the page top (pixel comparison). I did not open those 3 files, because the stage allows 3 screenshots.

## Headings and settings

Each result sits under a heading that names its setting: the paper's figures under "What the paper showed" and "Paper's result (4,000 sorted tables, its own tuning and held-out sets)"; the 100-image baseline under "Reproduction check"; the ramp, the sorted winner and the shuffled ramp under headings that name the 2,000 held-out images or the 334 development images; the paper's searched-table result beside ours under "Difference in setup from the paper's searched tables", in the study section and not on the first screen.

## Copy pass

A plain-language pass over the site copy (index.html and the strings in src/main.ts): the 2 copy edits above. A comparison of the facts in the extracted copy before and after: all facts preserved. A scan for machine-sounding phrasing on index.html, src/main.ts, src/site.css and THIRD_PARTY_NOTICES.md: 0 hits.

## Not checked

A VoiceOver or NVDA session and a usability study with people (listed as unverified in qa/qa-report.json). The dark-mode screenshot was not opened; axe on desktop dark and the declared palette contrast check pass.

## 31 December 2026 review

The first screen, quantization grid and table bench still follow the project spec. Fresh checks covered five responsive/text states, dark mode, reduced motion and all bench controls. A missing favicon request was fixed with a small grid mark from the study's own visual language. The landing page's `noindex` tag was removed, and the 404 gained the same icon and a keyboard skip link. The copy pass kept the research language and its qualifications. Hosted checks passed at the phone and desktop sizes. See `UI-REVIEW.md`, `COPY_REVIEW.md` and `qa/ui-review-2026-12-31.json` for the current checks.

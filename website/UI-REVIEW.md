# UI review

Reviewed 31 December 2026 against the UI spec and the live application.

The first screen puts the paper's searched-table result beside the fixed-ramp result, with the sample size and control visible. The 8 by 8 table and zig-zag trace carry the main visual idea. I kept that layout, the paper-like background and the single green accent. The six-table bench, comparison picker, playback, export and disclosures remain reachable in the reading order.

A hosted browser run passed 17 checks. It covered benchmark selection, comparison results, the unregistered-pair message, playback and pause, two disclosures, export, first-tab focus, reduced motion, dark mode, phone widths and 200% text at phone and tablet sizes. The exported record passed `website/tools/check_export.py`. Five axe runs against the local build, whose files match the hosted release byte for byte, reported zero WCAG 2.1 A/AA violations. Axe left one incomplete contrast item on 15 chart-related nodes, which needs visual review. The custom 404 had no violations.

The main page no longer carries `noindex`. A grid favicon now loads on the study and 404 page. The nested 404 route returns 404, loads its icon, and exposes a visible skip link to the main heading.

Fresh Lighthouse 13.9.1 hosted lab runs scored 100 in performance, accessibility, best practices and SEO on desktop and mobile. LCP was 0.506 seconds on desktop and 0.930 seconds on mobile. CLS was 0.003 and 0. TBT was 0 and 25 milliseconds. These are single lab runs, not field data. The publication record is in `qa/ui-review-2026-12-31.json`.

The complete data-build command remains blocked because the public checkout lacks `results/extension-run.json` and `results/receipts/extension-run-1.json.gz`. I built the site from its checked-in `website/public/data.json` and did not regenerate or alter study data. A VoiceOver review and an OS-level reduced-motion review remain untested.

The machine-readable results are in `qa/ui-review-2026-12-31.json`.

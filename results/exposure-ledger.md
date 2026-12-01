# Exposure ledger

Which images were opened, by what, before and after the seal. Split rule (`src/pipeline.split`): within each class, files sorted by name; index 0 is the development slice, index 1 is reserved, indices 2 to 9 are the evaluation pool.

| Date | Run | Images opened | Purpose |
|---|---|---|---|
| 2026-12-01 | baseline dev-01 (stopped after 3 of 72 settings) | development, classes divisible by 3, 334 images | baseline, timing |
| 2026-12-01 | encode-only rate check (no model) | development, classes divisible by 10, 100 images | quality-50 rate, ramp rates |
| 2026-12-01 | baseline dev-02 | development, classes divisible by 10, 100 images | baseline verdict, power check |
| 2026-12-01 | tests/test_smoke.py | development, first 3 images | code check |
| 2026-12-01, after the seal | sealed extension run-1 | development, all 1,000 images (rates), 334 of them scored; then the evaluation cohort, indices 2 and 3, 2,000 images | phase A selection (selection.json written 18:06, before the cohort was opened); phase B cohort scoring |

Reserved (index 1) and evaluation pool (indices 2 to 9): file names listed by `split()`, no image content opened by any run, test or check up to the seal. After the seal, run-1 opened indices 2 and 3 only; index 1 and indices 4 to 9 (7,000 images) are still unopened.

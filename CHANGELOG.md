# Changes to claims, dated

## 22 December 2026

The published README carried two claims that the data do not support. Both were corrected in the README on this date; the text as it stood before the correction is preserved at git tag `baseline-2026-12-22` and quoted here.

| # | Claim as published | Replacement | Evidence |
| --- | --- | --- | --- |
| 1 | "The larger part of the swing is in the dollar conversion, not in the volume of output." (the 2020 move) | Real output accounts for 9.48 of the 12.25 log points and the price and conversion residual for 2.77. | `outputs/annual_bridge.csv`, 2020 row; `bridge.py`; reproduced in `test_bridge.py`. |
| 2 | "On this measure the two countries did not converge at any point in the series." (constant 2015 dollars) | There was no crossing, but the ratio moved Bangladesh's way in 16 of the 38 annual changes. Reported as annual catch-up, not as convergence. | `outputs/annual_bridge.csv`, `catchup` column. |

Both were statements about direction, not about the underlying figures. No value in the cleaned table changed, and `check_values.py` still matches all 585 cells to the raw World Bank responses.

## Added on the same date

- `bridge.py`, `test_bridge.py` and the five tables in `outputs/`: the annual bridge, the timing scenarios, the revision each year would need to tie, the Sri Lanka control and the residual split.
- `charts/5_growth_bridge.png` and `charts/6_fiscal_year_overlap.png`.
- The optional local-currency pull in `data/optional/` and the deflator and conversion split it makes possible. This is an addition, not a correction: the published 12.25 and 9.48 are unchanged by it.
- The 2030 tie hurdle (0.5556% a year in the ratio), the fragility flags for 2018 and 2024, and the Sri Lanka 2023 sign reversal.

## Not changed

The six crossing years, the 2024 gap of 2.14 dollars, the annual series and the four original charts are as published.

# Bangladesh and India: what the GDP per capita crossing actually shows

Aditya Patil, Bengaluru

**PDF:** [Aditya Patil - South Asia GDP.pdf](<Aditya Patil - South Asia GDP.pdf>). Seven pages, same numbers as here, with all six charts.

## The question

Bangladesh passed India on GDP per capita in the late 2010s. That was reported widely at the time. The question here is whether it is a reversal in living standards or a movement in dollar prices, and the World Bank series answer it cleanly because they carry the same countries in three different units.

## The answer

In current US dollars the crossing is real: Bangladesh led from 2019 to 2024 and the 2024 gap was 2.14 dollars per person. In constant 2015 dollars and at purchasing power parity India led in every year of the series. A crossing and a catch-up are different things, though. On the constant-dollar measure Bangladesh drew closer to India in 16 of the 38 annual changes, so the honest reading is that there was catch-up without a crossing, not that nothing happened until 2019.

The strongest counterexample sits next to that headline. The 2024 lead is 2.14 dollars on figures of 2,593 and 2,591, and 2018 was the same the other way: India ahead by 1.01 dollars. A one-sided change of 0.10% in Bangladesh's figure flips both years, so two of the comparisons this page leans on are inside a rounding-sized revision.

## What the data shows

In current US dollars the crossing is real. Bangladesh first goes ahead in 2019, at 2,130 dollars per person against India's 2,041. It stays ahead for six years: 2019 through 2024, with 2024 the closest of them at 2,593 against 2,591. In 2025 India is ahead again, 2,670 against 2,597, so the episode has closed.

In constant 2015 US dollars it never happened. India is ahead in every year from 1987 to 2025. The gap was 16 dollars in 1987 (469 against 453), about 65 dollars in 1990, 372 dollars in 2019 (1,936 against 1,564) and 555 dollars in 2025 (2,540 against 1,985). The ratio moved Bangladesh's way in 16 of the 38 annual changes, so on this measure there was annual catch-up in both directions and never a crossing.

At purchasing power parity it did not happen either. India is ahead in every year from 1990, the first year this series covers, through 2025, when the figures are 11,825 and 10,154.

So the crossing exists in one unit and disappears in the other two. The current-dollar line is a ratio of two things: real output and the price of a country's currency. The 2020 move shows which of the two did most of the work. India's current-dollar figure fell from 2,041 to 1,907 while Bangladesh's rose from 2,130 to 2,249. In constant 2015 dollars India's figure fell much less, from 1,936 to 1,807, and Bangladesh's rose from 1,564 to 1,605. Taking logs of the ratio so that the two parts add up to the whole, the ratio rose 12.25 points that year: 9.48 points from relative real output, and the remaining 2.77 from prices and the dollar conversion. About three quarters of the 2020 move is therefore real output, and about a quarter is the conversion.

## The residual, split once more

The optional local-currency pull makes it possible to break the 2.77 into two pieces, using current local currency per person (C), constant 2015 local currency per person (K) and current US dollars per person (U):

    log U = log K + log(C/K) - log(C/U)

The first term is volume, the second is the local deflator, and the third is the conversion rate. Differenced between Bangladesh and India for 2020, the 12.25 points divide as 9.48 volume, -0.93 relative deflator and 3.70 conversion. The deflator worked slightly against the ratio that year; the currency movement did the rest.

2023 is the mirror image. The ratio fell 12.92 points: -1.79 from volume, +3.25 from the relative deflator and -14.37 from conversion, as the taka moved against the rupee. In 2020 real output decided the year; in 2023 the exchange rate did.

The implied conversion rate from these two series, C/U, matches the World Bank's own alternative conversion factor (PA.NUS.ATLS) to six decimals in every year of the pull, which is the check that the identity is being applied to consistent data.

Sri Lanka shows the same mechanism outside the comparison. In 2023 its current-dollar figure rose 14.1% while its constant-dollar figure fell 1.4%: a sign reversal that only prices and the currency can produce. That year is in `outputs/sri_lanka.csv` and is not drawn on the country charts.

## The calendar problem

The two observations labelled 2020 do not cover the same twelve months. India's fiscal year ends in March and Bangladesh's in June, and the World Bank assigns a fiscal year to the calendar year containing most of it, so India's 2020 is April 2020 to March 2021 and Bangladesh's 2020 is July 2019 to June 2020. They share April, May and June 2020, three months.

A crude way to see the size of the problem is to weight India's 2020 level towards its 2019 level. At no weight the gap is 342 dollars; at 75% weight on the prior year it is 241 dollars. That is a sensitivity, not a reconstruction: quarterly flows, an aligned conversion and matching population would be needed to rebuild the year properly, and nothing here supports announcing 2016 as an official first crossing.

## Files

- `data/` raw API responses, one JSON file per indicator, kept as the source of record
- `data/optional/` the separately dated pull of four extra series (local currency levels, constant local currency, the alternative conversion factor, constant PPP)
- `data/south_asia_gdp_per_capita.csv` the cleaned table, 117 rows, one per country-year
- `clean_data.py` builds the CSV from the raw JSON
- `check_values.py` re-reads every value in the CSV against the raw JSON and fails on any mismatch (585 values checked, none mismatched)
- `bridge.py` splits the change in the Bangladesh-India ratio into volume and residual, and the residual into deflator and conversion; writes the five tables in `outputs/`
- `test_bridge.py` the checks behind every number quoted above
- `queries.sql` the comparisons above as SQL, including the crossing years and the count of years Bangladesh is ahead in each unit
- `make_charts.py` builds the six charts
- `build_pdf.py` builds the PDF from the charts and the bridge tables
- `charts/` the charts
- `outputs/` annual bridge, timing scenarios, the revision each year would need to tie, the Sri Lanka control and the residual split
- `sources.md` exact API URLs, pull dates and the fiscal-year note

## Running it

```
python3 clean_data.py
python3 check_values.py
python3 bridge.py
python3 -m unittest -v test_bridge
python3 make_charts.py
python3 build_pdf.py
```

No dependencies beyond the standard library and matplotlib.

## Series used

| Series | Indicator | Coverage |
| --- | --- | --- |
| GDP per capita, current US$ | NY.GDP.PCAP.CD | 1987-2025 |
| GDP per capita, constant 2015 US$ | NY.GDP.PCAP.KD | 1987-2025 |
| GDP per capita, PPP international $ | NY.GDP.PCAP.PP.CD | 1990-2025 |
| Inflation, consumer prices | FP.CPI.TOTL.ZG | 1987-2025 |
| GDP growth, constant prices | NY.GDP.MKTP.KD.ZG | 1987-2025 |
| GDP per capita, current local currency | NY.GDP.PCAP.CN | 1987-2025, optional pull |
| GDP per capita, constant 2015 local currency | NY.GDP.PCAP.KN | 1987-2025, optional pull |
| Alternative conversion factor, LCU per US$ | PA.NUS.ATLS | 1987-2025, optional pull |
| GDP per capita, constant 2021 PPP $ | NY.GDP.PCAP.PP.KD | 1990-2025, optional pull |

PPP is quoted in current international dollars; it is a level comparison across countries, not a growth measure. Growth is read from the constant local currency series. Missing observations are kept as empty cells rather than filled.

## What changed on 22 December 2026

Two claims in the published version were wrong or too strong. Both are kept here, dated, so the change can be read or reversed. The original text is also in git at tag `baseline-2026-12-22`.

| Claim as published | What the data show | Where |
| --- | --- | --- |
| "The larger part of the swing is in the dollar conversion, not in the volume of output." (2020) | Real output accounts for 9.48 of the 12.25 log points and conversion the remaining 2.77, so the larger part is output. | Corrected in the text above; the sentence no longer appears. |
| "On this measure the two countries did not converge at any point in the series." | Bangladesh drew closer in the constant-dollar ratio in 16 of the 38 annual changes. There was no crossing, but there was annual catch-up. | Replaced by the count in "What the data shows". |

Nothing was deleted to make room for these: the crossing years, the annual series and the original six-year episode are unchanged.

## What would overturn this

A World Bank revision that moves the 2024 gap by more than a couple of dollars would end the current-dollar episode early. A different conversion base or a PPP revision could change the PPP picture, though not the constant-price one. Rebuilding the fiscal years from quarterly data could move the 2020 attribution by a few points either way. If Bangladesh's rebasing (2016) is the cause of the catch-up rather than growth in output, archived vintages would show the series jumping at a revision rather than drifting; I have not yet compared vintages, so that stays a hypothesis.

GDP per person is output, not consumption, and says nothing about distribution; the comparison is between averages of very large populations.

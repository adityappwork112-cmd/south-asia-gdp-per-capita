# Bangladesh and India: what the GDP per capita crossing actually shows

Aditya Patil, Bengaluru

**PDF:** [Aditya Patil - South Asia GDP.pdf](<Aditya Patil - South Asia GDP.pdf>). Five pages, same numbers as here, with the four charts.

## The question

Bangladesh passed India on GDP per capita in the late 2010s. That was reported widely at the time. The question here is whether it is a reversal in living standards or a movement in dollar prices, and the World Bank series answer it cleanly because they carry the same countries in three different units.

## What the data shows

In current US dollars the crossing is real. Bangladesh first goes ahead in 2019, at 2,130 dollars per person against India's 2,041. It stays ahead for six years: 2019 through 2024, with 2024 the closest of them at 2,593 against 2,591. In 2025 India is ahead again, 2,670 against 2,597, so the episode has closed.

In constant 2015 US dollars it never happened. India is ahead in every year from 1987 to 2025. The gap was 16 dollars in 1987 (469 against 453), about 65 dollars in 1990, 372 dollars in 2019 (1,936 against 1,564) and 555 dollars in 2025 (2,540 against 1,985). On this measure the two countries did not converge at any point in the series.

At purchasing power parity it did not happen either. India is ahead in every year from 1990, the first year this series covers, through 2025, when the figures are 11,825 and 10,154.

So the crossing exists in one unit and disappears in the other two. The current-dollar line is a ratio of two things: real output and the price of a country's currency. The 2020 move shows which of the two did most of the work. India's current-dollar figure fell from 2,041 to 1,907 while Bangladesh's rose from 2,130 to 2,249. In constant 2015 dollars India's figure fell much less, from 1,936 to 1,807, and Bangladesh's rose from 1,564 to 1,605. Taking logs of the ratio so that the two parts add up to the whole, the ratio rose 12.25 points that year: 9.48 points from relative real output, and the remaining 2.77 from prices and the dollar conversion. About three quarters of the 2020 move is therefore real output, and about a quarter is the conversion.

The series here are World Bank national accounts data. They are the same numbers the reports were based on. What changes between them is the unit, not the underlying collection.

## Files

- `data/` raw API responses, one JSON file per indicator, kept as the source of record
- `data/south_asia_gdp_per_capita.csv` the cleaned table, 117 rows, one per country-year
- `clean_data.py` builds the CSV from the raw JSON
- `check_values.py` re-reads every value in the CSV against the raw JSON and fails on any mismatch (585 values checked, none mismatched)
- `queries.sql` the comparisons above as SQL, including the crossing years and the count of years Bangladesh is ahead in each unit
- `make_charts.py` builds the four charts
- `charts/` the four charts
- `sources.md` exact API URLs and pull date

## Running it

```
python3 clean_data.py
python3 check_values.py
python3 make_charts.py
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

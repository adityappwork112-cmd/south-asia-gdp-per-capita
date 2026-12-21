# Sources

All series pulled from the World Bank Open Data API on 22 December 2026. The API reported `lastupdated` 2026-12-16 on every response in this repository.

Countries: India (IND), Bangladesh (BGD), Sri Lanka (LKA). Period: 1987 to 2025.

## Core pull

- GDP per capita, current US$ — NY.GDP.PCAP.CD
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.CD?format=json&date=1987:2025&per_page=500
- GDP per capita, constant 2015 US$ — NY.GDP.PCAP.KD
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.KD?format=json&date=1987:2025&per_page=500
- GDP per capita, PPP international $ — NY.GDP.PCAP.PP.CD
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.PP.CD?format=json&date=1987:2025&per_page=500
- Inflation, consumer prices, annual % — FP.CPI.TOTL.ZG
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/FP.CPI.TOTL.ZG?format=json&date=1987:2025&per_page=500
- GDP growth, annual % — NY.GDP.MKTP.KD.ZG
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.MKTP.KD.ZG?format=json&date=1987:2025&per_page=500

Each raw response is stored unedited in `data/`, named after its indicator code, so any figure in the charts or this README can be traced back to the exact payload it came from.

## Optional pull, dated separately

Pulled on 22 December 2026, same API, same countries and period, stored in `data/optional/`. These four are not needed to reproduce the charts; they support the residual split and the PPP robustness check. `bridge.py` reads them only if the folder is present, and skips the split if it is not.

- GDP per capita, current local currency — NY.GDP.PCAP.CN
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.CN?format=json&date=1987:2025&per_page=500
- GDP per capita, constant 2015 local currency — NY.GDP.PCAP.KN
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.KN?format=json&date=1987:2025&per_page=500
- Alternative conversion factor, LCU per US$ — PA.NUS.ATLS
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/PA.NUS.ATLS?format=json&date=1987:2025&per_page=500
- GDP per capita, constant 2021 PPP $ — NY.GDP.PCAP.PP.KD
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.PP.KD?format=json&date=1987:2025&per_page=500

Units: PP.CD is current international dollars, PP.KD is constant 2021 international dollars. Neither is a growth measure. Change is read from the constant local currency series (KN) and, for the charts, from KD; levels are compared across countries with PP.CD.

## Fiscal-year labels

The World Bank assigns a fiscal year to the calendar year that contains the larger share of it: a fiscal year ending before 30 June is labelled with its first calendar year, and one ending on or after 30 June with its second. India's fiscal year ends in March and Bangladesh's in June, so the two observations labelled 2020 cover April 2020 to March 2021 (India) and July 2019 to June 2020 (Bangladesh). They share three months.

- World Bank Data Help Desk, "Are all WDI series on a calendar year reporting period?"
  https://datahelpdesk.worldbank.org/knowledgebase/articles/201203-are-all-wdi-series-on-a-calendar-year-reporting-pe

`outputs/timing_scenarios.csv` records the sensitivity that follows from this, and `charts/6_fiscal_year_overlap.png` draws the two fiscal years. Both mix annual levels; neither reconstructs quarterly GDP.

## Other references

- World Bank, WDI country metadata for India and Bangladesh, for the fiscal-year end dates: https://databank.worldbank.org/metadataglossary/world-development-indicators/country/IND and .../BGD
- IMF Country Report 23/66, Bangladesh, box on the 2016 rebasing, for the hypothesis that the level shift is a revision rather than growth: https://www.imf.org/-/media/files/publications/cr/2023/english/1bgdea2023001.pdf
- Feenstra, Inklaar and Timmer, "The Next Generation of the Penn World Table", for why constant-price and PPP comparisons answer different questions: https://pubs.aeaweb.org/doi/10.1257/aer.20130954

Values marked empty by the World Bank (for example PPP before 1990) are kept as empty cells rather than filled or interpolated.

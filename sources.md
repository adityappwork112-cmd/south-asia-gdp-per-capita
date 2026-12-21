# Sources

All series pulled from the World Bank Open Data API on 22 December 2026.

Countries: India (IND), Bangladesh (BGD), Sri Lanka (LKA). Period: 1987 to 2025.

- GDP per capita, current US$
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.CD?format=json&date=1987:2025&per_page=500
- GDP per capita, constant 2015 US$
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.KD?format=json&date=1987:2025&per_page=500
- GDP per capita, PPP international $
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.PCAP.PP.CD?format=json&date=1987:2025&per_page=500
- Inflation, consumer prices, annual %
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/FP.CPI.TOTL.ZG?format=json&date=1987:2025&per_page=500
- GDP growth, annual %
  https://api.worldbank.org/v2/country/IND;BGD;LKA/indicator/NY.GDP.MKTP.KD.ZG?format=json&date=1987:2025&per_page=500

The API reported `lastupdated` 2026-12-16 for the GDP per capita current US$ extract. Each raw response is stored unedited in `data/`, named after its indicator code, so any figure in the charts or the README can be traced back to the exact payload it came from.

Values marked empty by the World Bank (for example PPP before 1990) are kept as empty cells rather than filled or interpolated.

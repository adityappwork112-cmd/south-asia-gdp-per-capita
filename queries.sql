-- Queries used on the cleaned table.
-- Load data/south_asia_gdp_per_capita.csv into a table with these columns:

CREATE TABLE south_asia_gdp (
    iso3                    TEXT,
    country                 TEXT,
    year                    INTEGER,
    gdp_pc_current_usd      REAL,
    gdp_pc_constant_2015_usd REAL,
    gdp_pc_ppp_intl_usd     REAL,
    inflation_pct           REAL,
    real_gdp_growth_pct     REAL
);

-- 1. The crossing: years where Bangladesh is ahead of India in current dollars
SELECT a.year,
       a.gdp_pc_current_usd AS india,
       b.gdp_pc_current_usd AS bangladesh,
       ROUND(b.gdp_pc_current_usd - a.gdp_pc_current_usd, 1) AS gap_usd
FROM south_asia_gdp a
JOIN south_asia_gdp b ON b.year = a.year
WHERE a.iso3 = 'IND' AND b.iso3 = 'BGD'
  AND b.gdp_pc_current_usd > a.gdp_pc_current_usd
ORDER BY a.year;

-- 2. Same comparison in constant 2015 dollars: how many years is Bangladesh ahead
SELECT COUNT(*) AS years_bangladesh_ahead_constant_prices
FROM south_asia_gdp a
JOIN south_asia_gdp b ON b.year = a.year
WHERE a.iso3 = 'IND' AND b.iso3 = 'BGD'
  AND b.gdp_pc_constant_2015_usd > a.gdp_pc_constant_2015_usd;

-- 3. Same comparison at PPP
SELECT COUNT(*) AS years_bangladesh_ahead_ppp
FROM south_asia_gdp a
JOIN south_asia_gdp b ON b.year = a.year
WHERE a.iso3 = 'IND' AND b.iso3 = 'BGD'
  AND b.gdp_pc_ppp_intl_usd > a.gdp_pc_ppp_intl_usd;

-- 4. The gap in constant prices, first and last year of the series
SELECT year, country, gdp_pc_constant_2015_usd
FROM south_asia_gdp
WHERE year IN (1987, 1990, 2025)
ORDER BY year, country;

-- 5. Growth and inflation around the crossing
SELECT year, country, gdp_pc_current_usd, real_gdp_growth_pct, inflation_pct
FROM south_asia_gdp
WHERE year BETWEEN 2018 AND 2025 AND iso3 IN ('IND', 'BGD')
ORDER BY year, country;

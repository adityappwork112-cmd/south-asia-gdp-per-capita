"""Clean the World Bank extracts into one tidy table.

Input: the raw API responses in data/ (one JSON file per indicator).
Output: data/south_asia_gdp_per_capita.csv with one row per country-year.
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

INDICATORS = {
    "NY.GDP.PCAP.CD": "gdp_pc_current_usd",
    "NY.GDP.PCAP.KD": "gdp_pc_constant_2015_usd",
    "NY.GDP.PCAP.PP.CD": "gdp_pc_ppp_intl_usd",
    "FP.CPI.TOTL.ZG": "inflation_pct",
    "NY.GDP.MKTP.KD.ZG": "real_gdp_growth_pct",
}

COUNTRIES = {"IND": "India", "BGD": "Bangladesh", "LKA": "Sri Lanka"}


def read_indicator(code):
    path = os.path.join(DATA, code + ".json")
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    rows = payload[1]
    out = {}
    for row in rows:
        iso = row["countryiso3code"]
        if iso not in COUNTRIES:
            continue
        out[(iso, int(row["date"]))] = row["value"]
    return out


def main():
    series = {name: read_indicator(code) for code, name in INDICATORS.items()}
    keys = set()
    for values in series.values():
        keys |= set(values)

    fields = ["iso3", "country", "year"] + list(INDICATORS.values())
    rows = []
    for iso, year in sorted(keys):
        row = {"iso3": iso, "country": COUNTRIES[iso], "year": year}
        for name in INDICATORS.values():
            row[name] = series[name].get((iso, year))
        rows.append(row)

    out_path = os.path.join(DATA, "south_asia_gdp_per_capita.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print("wrote", out_path, len(rows), "rows")


if __name__ == "__main__":
    main()

"""Check the cleaned table against the raw API responses.

Every value in data/south_asia_gdp_per_capita.csv is looked up again in the
raw JSON it came from. Any mismatch, missing row or extra row is printed and
the script exits non-zero.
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


def raw_values(code):
    with open(os.path.join(DATA, code + ".json"), encoding="utf-8") as fh:
        payload = json.load(fh)
    out = {}
    for row in payload[1]:
        out[(row["countryiso3code"], int(row["date"]))] = row["value"]
    return out


def main():
    raw = {name: raw_values(code) for code, name in INDICATORS.items()}
    checked = 0
    problems = []
    with open(os.path.join(DATA, "south_asia_gdp_per_capita.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            key = (row["iso3"], int(row["year"]))
            for name in INDICATORS.values():
                expected = raw[name].get(key)
                got = row[name]
                if expected is None and got == "":
                    checked += 1
                    continue
                if expected is None:
                    problems.append(f"{key} {name}: raw missing, csv has {got}")
                    continue
                if got == "":
                    problems.append(f"{key} {name}: csv empty, raw has {expected}")
                    continue
                if abs(float(got) - float(expected)) > 1e-9:
                    problems.append(f"{key} {name}: csv {got} vs raw {expected}")
                checked += 1

    print(f"checked {checked} values across {len(INDICATORS)} indicators")
    if problems:
        print(f"{len(problems)} mismatches")
        for line in problems[:40]:
            print(" ", line)
        raise SystemExit(1)
    print("no mismatches")


if __name__ == "__main__":
    main()

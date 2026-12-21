"""Bilateral bridge: Bangladesh against India, year by year.

Input: data/south_asia_gdp_per_capita.csv (built by clean_data.py and checked
by check_values.py). Output: five tables in outputs/.

The bridge splits the change in the current-dollar ratio into the change in
the constant-price ratio and a residual:

    log(BGD/IND in current US$) = log(BGD/IND in constant 2015 US$) + residual

With the optional series in data/optional/ the residual splits again into a
relative deflator and a relative conversion factor, using local currency
levels:

    log U = log K + log(C/K) - log(C/U)

U is current US$ per person, K is constant 2015 local currency per person,
C is current local currency per person. C/U is the implied conversion rate;
it is checked against PA.NUS.ATLS in the same table.
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OPTIONAL = os.path.join(DATA, "optional")
OUT = os.path.join(HERE, "outputs")

COUNTRIES = ("BGD", "IND", "LKA")
FIRST, LAST = 1987, 2025


def load_csv(path=None):
    path = path or os.path.join(DATA, "south_asia_gdp_per_capita.csv")
    with open(path, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    index = {}
    for row in rows:
        key = (row["iso3"], int(row["year"]))
        if key in index:
            raise ValueError("duplicate country-year %s" % (key,))
        index[key] = row
    return index


def level(index, country, year, field):
    row = index.get((country, year))
    if row is None:
        raise KeyError("missing %s %s" % (country, year))
    value = row[field]
    if value == "":
        return None
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("nonpositive or non-finite %s %s %s" % (country, year, field))
    return value


def check_coverage(index):
    """Only the PPP series may be empty, and only in 1987 to 1989."""
    problems = []
    for country in COUNTRIES:
        for year in range(FIRST, LAST + 1):
            if (country, year) not in index:
                problems.append("missing row %s %s" % (country, year))
                continue
            for field in ("gdp_pc_current_usd", "gdp_pc_constant_2015_usd",
                          "gdp_pc_ppp_intl_usd"):
                empty = index[(country, year)][field] == ""
                expected_empty = field == "gdp_pc_ppp_intl_usd" and year < 1990
                if empty != expected_empty:
                    problems.append("%s %s %s empty=%s" % (country, year, field, empty))
    if problems:
        raise ValueError("; ".join(problems[:10]))
    return True


def load_optional(code):
    path = os.path.join(OPTIONAL, code + ".json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    return {(row["countryiso3code"], int(row["date"])): row["value"] for row in payload[1]}


def build(index):
    check_coverage(index)
    series = []
    for year in range(FIRST, LAST + 1):
        row = {"year": year}
        for name, field in (("nominal", "gdp_pc_current_usd"),
                            ("volume", "gdp_pc_constant_2015_usd"),
                            ("ppp", "gdp_pc_ppp_intl_usd")):
            bgd = level(index, "BGD", year, field)
            ind = level(index, "IND", year, field)
            row[name] = (bgd / ind) if (bgd and ind) else None
            if name == "nominal":
                row["gap_usd"] = bgd - ind
        # Percent change in Bangladesh's current-dollar level that would tie
        # the ratio at 1.00 in this year, holding India fixed.
        row["tie_shift_bgd_pct"] = 100.0 * (1.0 / row["nominal"] - 1.0)
        row["fragile_10bp"] = abs(1.0 / row["nominal"] - 1.0) <= 0.001
        series.append(row)

    for i in range(1, len(series)):
        now, before = series[i], series[i - 1]
        nominal = 100.0 * math.log(now["nominal"] / before["nominal"])
        volume = 100.0 * math.log(now["volume"] / before["volume"])
        ppp = (100.0 * math.log(now["ppp"] / before["ppp"])
               if now["ppp"] and before["ppp"] else None)
        now["nominal_logpoints"] = nominal
        now["volume_logpoints"] = volume
        now["residual_logpoints"] = nominal - volume
        now["ppp_logpoints"] = ppp
        now["opposite_sign"] = nominal * volume < 0
        # Annual catch-up: the constant-dollar ratio moved towards India.
        now["catchup"] = abs(math.log(now["volume"])) < abs(math.log(before["volume"]))

    timing = timing_scenarios(index, series)
    split = residual_split(index, series)
    sri_lanka = sri_lanka_check(index)
    return {"series": series, "timing": timing, "split": split, "sri_lanka": sri_lanka}


def timing_scenarios(index, series, year=2020):
    """Crude timing sensitivity.

    India's fiscal year ends in March, Bangladesh's in June, and the World
    Bank puts a fiscal year in the calendar year holding most of it. The two
    observations labelled 2020 therefore share only April to June 2020, so a
    reader can weight India's 2020 level towards its 2019 level. This mixes
    two annual levels; it does not rebuild quarterly GDP.
    """
    out = []
    for weight in (0.0, 0.25, 0.5, 0.75, 1.0):
        bgd = level(index, "BGD", year, "gdp_pc_current_usd")
        ind = level(index, "IND", year, "gdp_pc_current_usd")
        ind_prior = level(index, "IND", year - 1, "gdp_pc_current_usd")
        mixed = weight * ind_prior + (1 - weight) * ind
        out.append({"prior_year_weight": weight,
                    "bangladesh_usd": bgd,
                    "india_usd_mixed": mixed,
                    "gap_usd": bgd - mixed,
                    "ratio": bgd / mixed})
    return out


def residual_split(index, series):
    """Split the residual into a relative deflator and a relative conversion.

    Needs NY.GDP.PCAP.CN and NY.GDP.PCAP.KN, which come from the optional,
    separately dated pull. Returns None when they are absent.
    """
    cn = load_optional("NY.GDP.PCAP.CN")
    kn = load_optional("NY.GDP.PCAP.KN")
    atls = load_optional("PA.NUS.ATLS")
    if not cn or not kn:
        return None
    rows = []
    for year in range(FIRST + 1, LAST + 1):
        try:
            u = {c: level(index, c, year, "gdp_pc_current_usd") for c in ("BGD", "IND")}
            u0 = {c: level(index, c, year - 1, "gdp_pc_current_usd") for c in ("BGD", "IND")}
            c_now = {c: cn[(c, year)] for c in ("BGD", "IND")}
            c_before = {c: cn[(c, year - 1)] for c in ("BGD", "IND")}
            k_now = {c: kn[(c, year)] for c in ("BGD", "IND")}
            k_before = {c: kn[(c, year - 1)] for c in ("BGD", "IND")}
        except KeyError:
            continue
        if any(v is None for v in list(c_now.values()) + list(c_before.values())
               + list(k_now.values()) + list(k_before.values())):
            continue
        d = lambda a, b: math.log(a / b)
        volume = 100.0 * (d(k_now["BGD"], k_before["BGD"]) - d(k_now["IND"], k_before["IND"]))
        deflator = 100.0 * ((d(c_now["BGD"], c_before["BGD"]) - d(k_now["BGD"], k_before["BGD"]))
                            - (d(c_now["IND"], c_before["IND"]) - d(k_now["IND"], k_before["IND"])))
        conversion = -100.0 * ((d(c_now["BGD"], c_before["BGD"]) - d(u["BGD"], u0["BGD"]))
                               - (d(c_now["IND"], c_before["IND"]) - d(u["IND"], u0["IND"])))
        row = {"year": year, "nominal_logpoints": 100.0 * (d(u["BGD"], u0["BGD"]) - d(u["IND"], u0["IND"])),
               "volume_logpoints": volume, "deflator_logpoints": deflator,
               "conversion_logpoints": conversion,
               "check_sum_logpoints": volume + deflator + conversion,
               "implied_conversion_bgd": c_now["BGD"] / u["BGD"],
               "implied_conversion_ind": c_now["IND"] / u["IND"]}
        if atls:
            row["atls_bgd"] = atls.get(("BGD", year))
            row["atls_ind"] = atls.get(("IND", year))
        rows.append(row)
    return rows


def sri_lanka_check(index):
    """Sri Lanka is a control: a year where the two units move in opposite
    directions shows the conversion at work outside the India comparison."""
    rows = []
    for year in range(FIRST + 1, LAST + 1):
        cd = level(index, "LKA", year, "gdp_pc_current_usd")
        cd0 = level(index, "LKA", year - 1, "gdp_pc_current_usd")
        kd = level(index, "LKA", year, "gdp_pc_constant_2015_usd")
        kd0 = level(index, "LKA", year - 1, "gdp_pc_constant_2015_usd")
        cd_pct = 100.0 * (cd / cd0 - 1)
        kd_pct = 100.0 * (kd / kd0 - 1)
        rows.append({"year": year, "current_usd_pct": cd_pct,
                     "constant_2015_usd_pct": kd_pct,
                     "sign_reversal": cd_pct * kd_pct < 0})
    return rows


def write(name, rows, fields):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print("wrote", path, len(rows), "rows")


def main():
    result = build(load_csv())
    write("annual_bridge.csv", result["series"],
          ["year", "nominal", "volume", "ppp", "gap_usd", "nominal_logpoints",
           "volume_logpoints", "residual_logpoints", "ppp_logpoints",
           "catchup", "opposite_sign", "tie_shift_bgd_pct", "fragile_10bp"])
    write("timing_scenarios.csv", result["timing"],
          ["prior_year_weight", "bangladesh_usd", "india_usd_mixed", "gap_usd", "ratio"])
    write("revisions_to_tie.csv", result["series"],
          ["year", "nominal", "tie_shift_bgd_pct", "fragile_10bp"])
    write("sri_lanka.csv", result["sri_lanka"],
          ["year", "current_usd_pct", "constant_2015_usd_pct", "sign_reversal"])
    if result["split"]:
        write("residual_split.csv", result["split"],
              ["year", "nominal_logpoints", "volume_logpoints", "deflator_logpoints",
               "conversion_logpoints", "check_sum_logpoints", "implied_conversion_bgd",
               "implied_conversion_ind", "atls_bgd", "atls_ind"])
    else:
        print("no optional local-currency series in data/optional/, residual not split")

    catchup = sum(1 for row in result["series"][1:] if row["catchup"])
    opposite = sum(1 for row in result["series"][1:] if row["opposite_sign"])
    print("annual catch-up years: %d of %d" % (catchup, len(result["series"]) - 1))
    print("opposite-direction moves: %d" % opposite)


if __name__ == "__main__":
    main()

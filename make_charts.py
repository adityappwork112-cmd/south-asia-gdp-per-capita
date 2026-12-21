"""Build the four charts from the cleaned table.

Output: charts/*.png, written without embedded metadata.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CHARTS = os.path.join(HERE, "charts")

COLORS = {"India": "#1f4e79", "Bangladesh": "#0f7b3f", "Sri Lanka": "#a03a1f"}


def load():
    rows = []
    with open(os.path.join(DATA, "south_asia_gdp_per_capita.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            for field in list(row):
                if field not in ("iso3", "country", "year"):
                    row[field] = float(row[field]) if row[field] != "" else None
            row["year"] = int(row["year"])
            rows.append(row)
    return rows


def series(rows, country, field):
    pts = [(r["year"], r[field]) for r in rows if r["country"] == country and r[field] is not None]
    return [p[0] for p in pts], [p[1] for p in pts]


def save(fig, name):
    path = os.path.join(CHARTS, name)
    fig.savefig(path, dpi=160, metadata={"Software": None})
    plt.close(fig)
    print("wrote", path)


def main():
    os.makedirs(CHARTS, exist_ok=True)
    rows = load()

    # 1. Current US dollars: the crossing
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for country in COLORS:
        x, y = series(rows, country, "gdp_pc_current_usd")
        ax.plot(x, y, color=COLORS[country], linewidth=2, label=country)
    ax.axvline(2019, color="#666666", linestyle="--", linewidth=1)
    ax.annotate("Bangladesh first ahead, 2019", xy=(2019, 2130), xytext=(2002, 2450),
                arrowprops={"arrowstyle": "->", "color": "#666666"}, fontsize=9, color="#333333")
    ax.set_title("GDP per capita in current US dollars, 1987 to 2025")
    ax.set_xlabel("Year")
    ax.set_ylabel("Current US$ per person")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    save(fig, "1_gdp_per_capita_current_usd.png")

    # 2. Constant 2015 dollars: no crossing
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for country in COLORS:
        x, y = series(rows, country, "gdp_pc_constant_2015_usd")
        ax.plot(x, y, color=COLORS[country], linewidth=2, label=country)
    ax.set_title("GDP per capita in constant 2015 US dollars, 1987 to 2025")
    ax.set_xlabel("Year")
    ax.set_ylabel("Constant 2015 US$ per person")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    save(fig, "2_gdp_per_capita_constant_2015_usd.png")

    # 3. PPP dollars: no crossing
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for country in COLORS:
        x, y = series(rows, country, "gdp_pc_ppp_intl_usd")
        ax.plot(x, y, color=COLORS[country], linewidth=2, label=country)
    ax.set_title("GDP per capita at purchasing power parity, 1990 to 2025")
    ax.set_xlabel("Year")
    ax.set_ylabel("PPP international $ per person")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    save(fig, "3_gdp_per_capita_ppp.png")

    # 4. The gap, India minus Bangladesh, both measures
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for field, label, colour in [
        ("gdp_pc_current_usd", "Current US$", "#a03a1f"),
        ("gdp_pc_constant_2015_usd", "Constant 2015 US$", "#1f4e79"),
    ]:
        ind = dict(zip(*series(rows, "India", field)))
        bgd = dict(zip(*series(rows, "Bangladesh", field)))
        years = sorted(set(ind) & set(bgd))
        ax.plot(years, [ind[y] - bgd[y] for y in years], color=colour, linewidth=2, label=label)
    ax.axhline(0, color="#333333", linewidth=1)
    ax.set_title("India minus Bangladesh, GDP per capita, 1987 to 2025")
    ax.set_xlabel("Year")
    ax.set_ylabel("Difference, US$ per person")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    save(fig, "4_india_minus_bangladesh_gap.png")


if __name__ == "__main__":
    main()

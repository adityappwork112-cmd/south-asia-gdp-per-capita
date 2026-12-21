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
# The three country charts carry India and Bangladesh only; Sri Lanka is a
# control series and lives in outputs/sri_lanka.csv.
PLOTTED = ("India", "Bangladesh")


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
    for country in PLOTTED:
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
    for country in PLOTTED:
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
    for country in PLOTTED:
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

    # 5. The bridge: volume against the price and conversion residual
    import datetime
    import matplotlib.dates as mdates

    with open(os.path.join(HERE, "outputs", "annual_bridge.csv"), encoding="utf-8") as fh:
        bridge_rows = [r for r in csv.DictReader(fh) if r["year"] >= "2018"]
    years = [int(r["year"]) for r in bridge_rows]
    volume = [float(r["volume_logpoints"]) for r in bridge_rows]
    residual = [float(r["residual_logpoints"]) for r in bridge_rows]
    total = [float(r["nominal_logpoints"]) for r in bridge_rows]

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.bar([y - 0.18 for y in years], volume, width=0.34, color=COLORS["Bangladesh"],
           label="Real output (constant 2015 US$)")
    ax.bar([y + 0.18 for y in years], residual, width=0.34, color=COLORS["Sri Lanka"],
           label="Price and conversion residual")
    ax.scatter(years, total, s=48, color="#333333", zorder=3, marker="D", label="Total change")
    ax.axhline(0, color="#333333", linewidth=1)
    ax.set_xticks(years)
    ax.set_title("What moved the Bangladesh-India ratio, 2018 to 2025")
    ax.set_xlabel("World Bank year label")
    ax.set_ylabel("Change in log ratio, points")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=9)
    save(fig, "5_growth_bridge.png")

    # 6. The two 2020 labels share three months
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = [
        ("India", 0, datetime.date(2019, 4, 1), datetime.date(2020, 3, 31), "2019"),
        ("India", 0, datetime.date(2020, 4, 1), datetime.date(2021, 3, 31), "2020"),
        ("Bangladesh", 1, datetime.date(2019, 7, 1), datetime.date(2020, 6, 30), "2020"),
        ("Bangladesh", 1, datetime.date(2020, 7, 1), datetime.date(2021, 6, 30), "2021"),
    ]
    for country, row, start, end, label in bars:
        ax.barh(row, (end - start).days, left=start, height=0.42,
                color=COLORS[country], alpha=0.85 if label == "2020" else 0.35)
        middle = start + (end - start) / 2
        ax.text(middle, row, "labelled " + label, ha="center", va="center",
                color="white" if label == "2020" else "#333333", fontsize=9)
    ax.axvspan(datetime.date(2020, 4, 1), datetime.date(2020, 6, 30),
               color="#666666", alpha=0.18)
    ax.annotate("April to June 2020: the only months\nthe two 2020 labels share",
                xy=(datetime.date(2020, 5, 15), 0.5), xytext=(datetime.date(2019, 7, 10), -0.6),
                fontsize=9, color="#333333",
                arrowprops={"arrowstyle": "->", "color": "#666666"})
    ax.set_xlim(datetime.date(2019, 7, 1), datetime.date(2021, 3, 31))
    ax.set_ylim(-1.0, 1.6)
    ax.set_yticks([0, 1], ["India", "Bangladesh"])
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_title("The fiscal years behind the 2020 comparison")
    ax.set_xlabel("Calendar time covered by each annual observation")
    ax.grid(axis="x", alpha=0.25)
    save(fig, "6_fiscal_year_overlap.png")


if __name__ == "__main__":
    main()

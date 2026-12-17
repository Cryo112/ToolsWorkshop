"""Person 3: youth unemployment and age of leaving the parental home.

Run from the repository root: python 3_jobs.py
Dependencies: pandas, numpy, matplotlib.
Plots are saved in jobs_charts/. Change SHOW_PLOTS to True for interactive windows.
All five charts use yth_demo_030 (leaving age) and une_rt_a
(youth unemployment). ilc_lvps08 is used only for the numeric cross-check.
"""

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

START_YEAR = 2013
END_YEAR = 2025
COMPARISON_YEAR = 2025
SHOW_PLOTS = False

# The exact country sample agreed by the group (Eurostat uses EL for Greece).
COUNTRIES = [
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE",
    "EL", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "MK", "PL",
    "PT", "RO", "SK", "SI", "ES", "SE"
]

OUTPUT = Path("jobs_charts")
OUTPUT.mkdir(exist_ok=True)


def find_file(filename):
    """Look in the repository root, data/, upload/, or beside the script."""
    script_dir = Path(__file__).resolve().parent
    for folder in [Path.cwd(), Path.cwd() / "data", Path.cwd() / "upload",
                   script_dir, script_dir / "data", script_dir.parent / "upload"]:
        candidate = folder / filename
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"Could not find {filename}. Place it in data/ or beside the script.")


def clean_data(filename, value_name, unit, age=None):
    """Filter the Eurostat CSV and retain country, year, value and flags."""
    data = pd.read_csv(find_file(filename))

    mask = (
        (data["freq"] == "A") &
        (data["sex"] == "T") &
        (data["unit"] == unit) &
        data["geo"].isin(COUNTRIES) &
        data["TIME_PERIOD"].between(START_YEAR, END_YEAR)
    )
    if age is not None:
        mask = mask & (data["age"] == age)

    data = data.loc[mask, ["geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"]]
    data = data.rename(columns={
        "TIME_PERIOD": "year",
        "OBS_VALUE": value_name,
        "OBS_FLAG": value_name + "_flag"
    })
    data[value_name] = pd.to_numeric(data[value_name], errors="coerce")
    data = data.dropna(subset=[value_name])

    assert not data.duplicated(["geo", "year"]).any(), "Duplicate country-years"
    return data


# 1. Load and clean the datasets.
jobs = clean_data(
    "03_une_rt_a_unemployment_by_sex_age.csv", "unemployment", "PC_ACT", "Y15-29"
)
parents = clean_data(
    "04_extra_ilc_lvps08_living_with_parents_18_34.csv",
    "living_with_parents", "PC", "Y18-34"
)

# Prefer Person 1's shared cleaned file if available.
# Its columns must be geo, year, leaving_age, with total sex and one row per country-year.
try:
    shared_file = find_file("leaving_age_clean.csv")
except FileNotFoundError:
    shared_file = None

if shared_file is not None:
    leaving = pd.read_csv(shared_file)
    leaving = leaving[
        leaving["geo"].isin(COUNTRIES) &
        leaving["year"].between(START_YEAR, END_YEAR)
    ][["geo", "year", "leaving_age"]].copy()
    leaving["leaving_age"] = pd.to_numeric(leaving["leaving_age"], errors="coerce")
    leaving = leaving.dropna(subset=["leaving_age"])
    assert not leaving.duplicated(["geo", "year"]).any()
else:
    leaving = clean_data("01_yth_demo_030_age_leaving_home.csv", "leaving_age", "AVG")


# 2. Verify coverage and merge by country and year.
expected = pd.MultiIndex.from_product(
    [COUNTRIES, range(START_YEAR, END_YEAR + 1)], names=["geo", "year"]
)
for name, data in [("Unemployment", jobs), ("Leaving age", leaving),
                   ("Living with parents", parents)]:
    missing = expected.difference(pd.MultiIndex.from_frame(data[["geo", "year"]]))
    print(f"{name}: {len(data)}/{len(expected)} observations, missing: {list(missing)}")

merged = leaving.merge(jobs, on=["geo", "year"], validate="one_to_one")
assert len(merged) == len(expected), "Main panel is not complete. Check the shared outcome file."
print(f"Matched unemployment/leaving-age observations: {len(merged)}")


# 3. Main 2025 scatter plot and Pearson correlation for all 28 countries.
def finish_plot(fig, filename):
    fig.tight_layout()
    fig.savefig(OUTPUT / filename, dpi=180, bbox_inches="tight")
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)


for year in [COMPARISON_YEAR]:
    snapshot = merged[merged["year"] == year]
    x = snapshot["unemployment"]
    y = snapshot["leaving_age"]
    r = x.corr(y)
    print(f"{year}: jobs vs leaving age, r = {r:.3f}, n = {len(snapshot)}")

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.scatter(x, y, color="#176b87", alpha=0.8)
    for _, row in snapshot.iterrows():
        ax.annotate(row["geo"], (row["unemployment"], row["leaving_age"]),
                    xytext=(4, 4), textcoords="offset points", fontsize=8)
    slope, intercept = np.polyfit(x, y, 1)
    xx = np.linspace(x.min(), x.max(), 100)
    ax.plot(xx, slope * xx + intercept, color="#dc7540")
    ax.set(title=f"Youth unemployment and leaving age, {year} (r = {r:.2f})",
           xlabel="Youth unemployment, ages 15–29 (% of labour force)",
           ylabel="Estimated age of leaving home (years)")
    ax.grid(alpha=0.2)
    finish_plot(fig, f"scatter_{year}.png")


# 4. Spain: comparison of trends with separate units on separate axes.
spain = merged[merged["geo"] == "ES"].sort_values("year")
fig, ax1 = plt.subplots(figsize=(11, 5))
ax2 = ax1.twinx()
line1, = ax1.plot(spain["year"], spain["unemployment"], marker="o",
                  color="#176b87", label="Youth unemployment")
line2, = ax2.plot(spain["year"], spain["leaving_age"], marker="s",
                  color="#dc7540", label="Leaving age")
ax1.set(xlabel="Year", ylabel="Unemployment (% of labour force)",
        title="Spain: youth unemployment and leaving age, 2013–2025")
ax2.set_ylabel("Leaving age (years)")
ax1.axvline(2020, color="grey", linestyle="--", alpha=0.7)
ax1.set_xticks(range(START_YEAR, END_YEAR + 1))
ax1.legend(handles=[line1, line2], loc="upper right")
ax1.grid(alpha=0.2)
finish_plot(fig, "spain_trends.png")


# 5. Changes across the pandemic onset and full study period.
# A direct test of the 2008 crisis onset is impossible in the agreed window.
for start, end in [(2019, 2020), (START_YEAR, END_YEAR)]:
    before = merged[merged["year"] == start]
    after = merged[merged["year"] == end]
    changes = before.merge(after, on="geo", suffixes=("_start", "_end"),
                           validate="one_to_one")
    changes["delta_unemployment"] = (
        changes["unemployment_end"] - changes["unemployment_start"]
    )
    changes["delta_leaving_age"] = (
        changes["leaving_age_end"] - changes["leaving_age_start"]
    )
    x = changes["delta_unemployment"]
    y = changes["delta_leaving_age"]
    r = x.corr(y)
    print(f"{start}–{end}: r(change) = {r:.3f}, n = {len(changes)}")
    print(f"  Unemployment rose in {(x > 0).sum()} countries; "
          f"both rose in {((x > 0) & (y > 0)).sum()}.")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.scatter(x, y, color="#176b87")
    for _, row in changes.iterrows():
        ax.annotate(row["geo"], (row["delta_unemployment"], row["delta_leaving_age"]),
                    xytext=(4, 4), textcoords="offset points", fontsize=8)
    ax.axhline(0, color="grey", linewidth=1)
    ax.axvline(0, color="grey", linewidth=1)
    ax.set(title=f"{start}–{end}: changes in unemployment and leaving age (r={r:.2f})",
           xlabel="Unemployment change (percentage points)",
           ylabel="Leaving-age change (years)")
    finish_plot(fig, f"changes_{start}_{end}.png")


# 6. Annual cross-country correlation across the complete 28-country panel.
annual = []
for year, data in merged.groupby("year"):
    annual.append({"year": year,
                   "r": data["unemployment"].corr(data["leaving_age"]),
                   "n": len(data)})
annual = pd.DataFrame(annual)
print("\nAnnual correlations:\n", annual.round(3).to_string(index=False))
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(annual["year"], annual["r"], color="#176b87", marker="o")
ax.axhline(0, color="grey", linewidth=1)
ax.set(title="Association between youth unemployment and leaving age, 2013–2025",
       xlabel="Year", ylabel="Pearson correlation across 28 countries")
ax.set_xticks(range(START_YEAR, END_YEAR + 1))
ax.set_ylim(-1, 1)
ax.grid(alpha=0.2)
finish_plot(fig, "annual_correlations.png")


# 7. Cross-check using the percentage of people aged 18–34 living with parents.
# Inner merge uses only available observations; missing MK 2025 is not imputed.
cross_check = merged.merge(parents, on=["geo", "year"], validate="one_to_one")
for year in [COMPARISON_YEAR]:
    data = cross_check[cross_check["year"] == year]
    print(f"\n{year} cross-check (n={len(data)}):")
    print(f"  unemployment vs parents: {data['unemployment'].corr(data['living_with_parents']):.3f}")
    print(f"  leaving age vs parents: {data['leaving_age'].corr(data['living_with_parents']):.3f}")

# Observation flags can signal comparability limitations; print them for review.
print("\nUnemployment flags by year:")
print(jobs.groupby("year")["unemployment_flag"].apply(lambda s: s.notna().sum()))
print("\nCharts saved to:", OUTPUT.resolve())
print("Interpretation: correlations are descriptive, not proof of causation.")

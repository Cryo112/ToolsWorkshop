import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

COUNTRIES = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI",
             "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL",
             "NO", "PL", "PT", "RO", "SE", "SI", "SK", "TR"]

FIRST_YEAR = 2013
LAST_YEAR = 2025

REGIONS = {
    "DK": "Nordic", "FI": "Nordic", "NO": "Nordic", "SE": "Nordic",
    "AT": "Western", "BE": "Western", "DE": "Western", "FR": "Western",
    "IE": "Western", "LU": "Western", "NL": "Western",
    "CY": "Southern", "ES": "Southern", "IT": "Southern", "MT": "Southern",
    "PT": "Southern", "TR": "Southern",
    "BG": "Central-Eastern", "CZ": "Central-Eastern", "EE": "Central-Eastern",
    "HR": "Central-Eastern", "HU": "Central-Eastern", "LT": "Central-Eastern",
    "LV": "Central-Eastern", "PL": "Central-Eastern", "RO": "Central-Eastern",
    "SI": "Central-Eastern", "SK": "Central-Eastern",
}

REGION_COLOURS = {
    "Nordic": "#1f77b4",
    "Western": "#2ca02c",
    "Southern": "#d62728",
    "Central-Eastern": "#ff7f0e",
}


def clean_eurostat(df, value_name, filters):
    rows = df
    for column, value in filters.items():
        rows = rows[rows[column] == value]

    out = rows[["geo", "TIME_PERIOD", "OBS_VALUE"]]
    out = out.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": value_name})

    out = out[out["geo"].isin(COUNTRIES)]
    out = out[out["year"].between(FIRST_YEAR, LAST_YEAR)]
    return out


def region_legend():
    handles = [Patch(color=colour, label=region) for region, colour in REGION_COLOURS.items()]
    plt.legend(handles=handles)


leaving = pd.read_csv("01_yth_demo_030_age_leaving_home.csv")

leaving_age = clean_eurostat(leaving, "leaving_age", {"sex": "T"})
leaving_age_m = clean_eurostat(leaving, "leaving_age_m", {"sex": "M"})
leaving_age_f = clean_eurostat(leaving, "leaving_age_f", {"sex": "F"})
print("leaving_age:", leaving_age.shape)
print("leaving_age_m:", leaving_age_m.shape)
print("leaving_age_f:", leaving_age_f.shape)

parents = pd.read_csv("04_extra_ilc_lvps08_living_with_parents_18_34.csv")
with_parents = clean_eurostat(parents, "with_parents_25_34",
    {"age": "Y25-34", "sex": "T", "unit": "PC"})
print("with_parents_25_34:", with_parents.shape)

leaving_clean = leaving_age.merge(leaving_age_m, on=["geo", "year"], how="outer")
leaving_clean = leaving_clean.merge(leaving_age_f, on=["geo", "year"], how="outer")
leaving_clean = leaving_clean.merge(with_parents, on=["geo", "year"], how="outer")
leaving_clean["region"] = leaving_clean["geo"].map(REGIONS)
leaving_clean["gender_gap"] = leaving_clean["leaving_age_m"] - leaving_clean["leaving_age_f"]

print("Merged table:", leaving_clean.shape)
print("Duplicate rows:", leaving_clean.duplicated(["geo", "year"]).sum())
print(leaving_clean[leaving_clean["leaving_age"].isna()][["geo", "year"]])

os.makedirs("outputs", exist_ok=True)

data_2024 = leaving_clean[leaving_clean["year"] == 2024].sort_values("leaving_age")
print(data_2024[["geo", "region", "leaving_age", "leaving_age_m", "leaving_age_f", "gender_gap"]])


plt.figure(figsize=(8, 9))
plt.barh(data_2024["geo"], data_2024["leaving_age"],
         color=data_2024["region"].map(REGION_COLOURS))
for i, value in enumerate(data_2024["leaving_age"]):
    plt.text(value + 0.2, i, f"{value:.1f}", va="center", fontsize=8)
plt.xlabel("Average age of leaving the parental home")
plt.title("Age young people leave home, 2024")
plt.xlim(0, 34)
region_legend()
plt.savefig("outputs/1_ranking_2024.png", dpi=150, bbox_inches="tight")
plt.close()


change = leaving_clean[leaving_clean["year"].isin([2013, 2024])]
change = change.pivot(index="geo", columns="year", values="leaving_age").dropna()
change["change"] = change[2024] - change[2013]
change = change.sort_values("change")
print("Change in leaving age 2013 -> 2024:")
print(change.round(1))

plt.figure(figsize=(8, 9))
plt.hlines(change.index, change[2013], change[2024], color="grey", alpha=0.5)
plt.scatter(change[2013], change.index, color="grey", label="2013")
plt.scatter(change[2024], change.index, color="#1f77b4", label="2024")
plt.xlabel("Average age of leaving the parental home")
plt.title("Leaving age 2013 vs 2024 (sorted by change)\nNote: Eurostat changed its method in 2021 (break in series)")
plt.legend()
plt.grid(axis="x", alpha=0.3)
plt.savefig("outputs/1_change_2013_2024.png", dpi=150, bbox_inches="tight")
plt.close()


gap_2024 = data_2024.sort_values("gender_gap")
print("Average gender gap 2024 (men - women):", round(gap_2024["gender_gap"].mean(), 1))
print("Countries where women leave later than men:",
      list(gap_2024[gap_2024["gender_gap"] < 0]["geo"]))
print("Correlation gender gap vs leaving age:",
      round(data_2024["gender_gap"].corr(data_2024["leaving_age"]), 2))

plt.figure(figsize=(8, 9))
plt.barh(gap_2024["geo"], gap_2024["gender_gap"],
         color=gap_2024["region"].map(REGION_COLOURS))
plt.axvline(0, color="black", linewidth=0.8)
plt.xlabel("Years men leave later than women")
plt.title("Gender gap in leaving age, 2024")
region_legend()
plt.savefig("outputs/1_gender_gap_2024.png", dpi=150, bbox_inches="tight")
plt.close()


print("Correlation leaving age vs % of 25-34 living with parents (2024):",
      round(data_2024["leaving_age"].corr(data_2024["with_parents_25_34"]), 2))

plt.figure(figsize=(9, 6))
plt.scatter(data_2024["with_parents_25_34"], data_2024["leaving_age"],
            color=data_2024["region"].map(REGION_COLOURS))
for _, row in data_2024.iterrows():
    plt.annotate(row["geo"], (row["with_parents_25_34"], row["leaving_age"]),
                 textcoords="offset points", xytext=(4, 4), fontsize=8)
plt.xlabel("% of 25-34 year olds living with their parents")
plt.ylabel("Average age of leaving the parental home")
plt.title("Two measures of leaving home late, 2024")
plt.grid(alpha=0.3)
region_legend()
plt.savefig("outputs/1_check_with_parents_2024.png", dpi=150, bbox_inches="tight")
plt.close()


years = leaving_clean[leaving_clean["year"].between(2013, 2024)].dropna(subset=["leaving_age"])
years_per_country = years.groupby("geo")["year"].nunique()
complete = years_per_country[years_per_country == 12].index
print("Countries left out of the region lines (missing years):",
      sorted(set(COUNTRIES) - set(complete)))

region_avg = (years[years["geo"].isin(complete)]
              .groupby(["year", "region"])["leaving_age"].mean()
              .unstack())
print(region_avg.round(1))

plt.figure(figsize=(9, 6))
for region, colour in REGION_COLOURS.items():
    plt.plot(region_avg.index, region_avg[region], marker="o", color=colour, label=region)
plt.axvline(2021, color="grey", linestyle="--", linewidth=1)
plt.text(2021.1, 29.8, "2021: Eurostat method change", fontsize=8, color="grey")
plt.xlabel("Year")
plt.ylabel("Average age of leaving the parental home")
plt.title("Leaving age by region, 2013-2024")
plt.legend(loc="upper left", bbox_to_anchor=(1, 1))
plt.grid(alpha=0.3)
plt.savefig("outputs/1_regions_over_time.png", dpi=150, bbox_inches="tight")
plt.close()


leaving_clean.to_csv("outputs/1_leaving_age.csv", index=False)
print("Saved outputs/1_leaving_age.csv:", leaving_clean.shape)

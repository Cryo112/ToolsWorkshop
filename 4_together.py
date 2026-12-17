import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

REGION_COLOURS = {
    "Nordic": "#1f77b4",
    "Western": "#2ca02c",
    "Southern": "#d62728",
    "Central-Eastern": "#ff7f0e",
}


def region_legend():
    handles = [Patch(color=colour, label=region) for region, colour in REGION_COLOURS.items()]
    plt.legend(handles=handles)


leaving = pd.read_csv("outputs/1_leaving_age.csv")
housing = pd.read_csv("outputs/2_housing.csv")

jobs = pd.read_csv("03_une_rt_a_unemployment_by_sex_age.csv")
jobs = jobs[(jobs["age"] == "Y15-29") & (jobs["sex"] == "T") & (jobs["unit"] == "PC_ACT")]
jobs = jobs[["geo", "TIME_PERIOD", "OBS_VALUE"]].rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": "youth_unemp"})

linked = leaving.merge(housing, on=["geo", "year"], how="outer")
linked = linked.merge(jobs, on=["geo", "year"], how="left")
print("Linked table:", linked.shape)
print("Duplicate rows:", linked.duplicated(["geo", "year"]).sum())

os.makedirs("outputs", exist_ok=True)
linked.to_csv("outputs/4_linked.csv", index=False)

data_2024 = linked[linked["year"] == 2024]

measures = ["cost_burden", "cost_burden_poor", "youth_income_pps", "hpi", "affordability", "youth_unemp"]
correlations = pd.DataFrame({
    "pearson": [data_2024["leaving_age"].corr(data_2024[m]) for m in measures],
    "spearman": [data_2024["leaving_age"].corr(data_2024[m], method="spearman") for m in measures],
}, index=measures).round(2)
print("Correlation with leaving age, 2024:")
print(correlations)

regions = (data_2024.groupby("region")[["leaving_age", "with_parents_25_34", "cost_burden",
                                        "cost_burden_poor", "youth_income_pps", "affordability"]]
           .mean().round(1).sort_values("leaving_age"))
print("Region averages, 2024:")
print(regions)


plt.figure(figsize=(9, 6))
plt.scatter(data_2024["cost_burden"], data_2024["leaving_age"],
            color=data_2024["region"].map(REGION_COLOURS))
for _, row in data_2024.iterrows():
    plt.annotate(row["geo"], (row["cost_burden"], row["leaving_age"]),
                 textcoords="offset points", xytext=(4, 4), fontsize=8)
plt.xlabel("Young people (15-29) spending over 40% of income on housing (%)")
plt.ylabel("Average age of leaving the parental home")
plt.title("Leaving age vs housing cost burden by region, 2024")
plt.grid(alpha=0.3)
region_legend()
plt.savefig("outputs/4_leaving_age_vs_cost_burden_regions.png", dpi=150, bbox_inches="tight")
plt.close()


y2015 = linked[linked["year"] == 2015][["geo", "region", "leaving_age"]]
y2024 = linked[linked["year"] == 2024][["geo", "leaving_age", "affordability"]]
change = y2015.merge(y2024, on="geo", suffixes=("_2015", "_2024"))
change["leaving_age_change"] = change["leaving_age_2024"] - change["leaving_age_2015"]
change["affordability_change"] = change["affordability"] - 100
change = change.dropna()
print("Countries in change comparison:", len(change))
print("Correlation change in affordability vs change in leaving age (2015-2024):",
      round(change["affordability_change"].corr(change["leaving_age_change"]), 2))
print(change.sort_values("affordability_change", ascending=False)
      [["geo", "affordability_change", "leaving_age_change"]].round(1))

plt.figure(figsize=(9, 6))
plt.scatter(change["affordability_change"], change["leaving_age_change"],
            color=change["region"].map(REGION_COLOURS))
for _, row in change.iterrows():
    plt.annotate(row["geo"], (row["affordability_change"], row["leaving_age_change"]),
                 textcoords="offset points", xytext=(4, 4), fontsize=8)
plt.axhline(0, color="black", linewidth=0.8)
plt.axvline(0, color="black", linewidth=0.8)
plt.xlabel("Change in affordability since 2015 (above 0 = homes harder to afford)")
plt.ylabel("Change in leaving age 2015-2024 (years)")
plt.title("Did leaving age rise where homes got harder to afford?")
plt.grid(alpha=0.3)
region_legend()
plt.savefig("outputs/4_change_affordability_vs_leaving_age.png", dpi=150, bbox_inches="tight")
plt.close()

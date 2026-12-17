import os
import pandas as pd
import matplotlib.pyplot as plt

# show all columns when printing a table
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

COUNTRIES = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI",
             "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL",
             "NO", "PL", "PT", "RO", "SE", "SI", "SK", "TR"]

FIRST_YEAR = 2013
LAST_YEAR = 2025

def clean_eurostat(df, value_name, filters):
    rows = df
    for column, value in filters.items():
        rows = rows[rows[column] == value]

    out = rows[["geo", "TIME_PERIOD", "OBS_VALUE"]]
    out = out.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": value_name})

    out = out[out["geo"].isin(COUNTRIES)]
    out = out[out["year"].between(FIRST_YEAR, LAST_YEAR)]
    return out


housing = pd.read_csv("02_ilc_lvho07a_housing_cost_overburden.csv")
print("Raw housing data:", housing.shape)


cost_burden = clean_eurostat(housing, "cost_burden", {"age": "Y15-29", "sex": "T", "rskpovth": "TOTAL"})

cost_burden_poor = clean_eurostat(housing, "cost_burden_poor",{"age": "Y15-29", "sex": "T", "rskpovth": "B_60"})

print("cost_burden:", cost_burden.shape)
print("cost_burden_poor:", cost_burden_poor.shape)



housing_clean = cost_burden.merge(cost_burden_poor, on=["geo", "year"])
print("Merged table:", housing_clean.shape)

print("Duplicate rows:", housing_clean.duplicated(["geo", "year"]).sum())

print(housing_clean[housing_clean["year"] == 2024]
      .sort_values("cost_burden", ascending=False)
      .head())


prices = pd.read_csv("06_extra_prc_hpi_a_house_price_index.csv")

hpi = clean_eurostat(prices, "hpi", {"purchase": "TOTAL", "unit": "I15_A_AVG"})
print("hpi:", hpi.shape)

housing_clean = housing_clean.merge(hpi, on=["geo", "year"], how="outer")
print("Merged table:", housing_clean.shape)

print(housing_clean[housing_clean.isna().any(axis=1)])

print(housing_clean[housing_clean["year"] == 2024].sort_values("hpi", ascending=False)[["geo", "hpi"]])

income = pd.read_csv("05_extra_ilc_di03_income_by_age_sex.csv")


youth_income_pps = clean_eurostat(income, "youth_income_pps",
    {"age": "Y18-24", "sex": "T", "statinfo": "MED_EI", "unit": "PPS"})
youth_income_nac = clean_eurostat(income, "youth_income_nac",
    {"age": "Y18-24", "sex": "T", "statinfo": "MED_EI", "unit": "NAC"})
print("youth_income_pps:", youth_income_pps.shape)
print("youth_income_nac:", youth_income_nac.shape)

housing_clean = housing_clean.merge(youth_income_pps, on=["geo", "year"], how="outer")
housing_clean = housing_clean.merge(youth_income_nac, on=["geo", "year"], how="outer")
print("Merged table:", housing_clean.shape)

print(housing_clean[housing_clean["year"] == 2024]
      .sort_values("youth_income_pps", ascending=False)
      [["geo", "youth_income_pps", "youth_income_nac"]])


youth_income_eur = clean_eurostat(income, "youth_income_eur",
    {"age": "Y18-24", "sex": "T", "statinfo": "MED_EI", "unit": "EUR"})
housing_clean = housing_clean.merge(youth_income_eur, on=["geo", "year"], how="outer")

housing_clean["income_own"] = housing_clean["youth_income_nac"]
switched = housing_clean["geo"].isin(["HR", "LT"])
housing_clean.loc[switched, "income_own"] = housing_clean.loc[switched, "youth_income_eur"]

income_2015 = housing_clean[housing_clean["year"] == 2015][["geo", "income_own"]]
income_2015 = income_2015.rename(columns={"income_own": "income_2015"})
housing_clean = housing_clean.merge(income_2015, on="geo", how="left")
housing_clean["income_index"] = housing_clean["income_own"] / housing_clean["income_2015"] * 100

housing_clean["affordability"] = housing_clean["hpi"] / housing_clean["income_index"] * 100

print("Merged table:", housing_clean.shape)
print(housing_clean[housing_clean["year"] == 2024]
      .sort_values("affordability", ascending=False)
      [["geo", "hpi", "income_index", "affordability"]].round(1))


leaving = pd.read_csv("01_yth_demo_030_age_leaving_home.csv")
leaving_age = clean_eurostat(leaving, "leaving_age", {"sex": "T"})
print("leaving_age:", leaving_age.shape)

housing_clean = housing_clean.merge(leaving_age, on=["geo", "year"], how="outer")
print("Merged table:", housing_clean.shape)

os.makedirs("outputs", exist_ok=True)
housing_clean[["geo", "year", "cost_burden", "cost_burden_poor", "hpi",
               "youth_income_pps", "youth_income_nac", "income_index", "affordability"]
              ].to_csv("outputs/2_housing.csv", index=False)
print("Saved outputs/2_housing.csv")

data_2024 = housing_clean[housing_clean["year"] == 2024]

print("Correlation with leaving age (2024):")
for column in ["cost_burden", "cost_burden_poor", "youth_income_pps", "affordability"]:
    pearson = data_2024["leaving_age"].corr(data_2024[column])
    spearman = data_2024["leaving_age"].corr(data_2024[column], method="spearman")
    print(f"  {column}: pearson {pearson:.2f}, spearman {spearman:.2f}")

os.makedirs("outputs", exist_ok=True)

plt.figure(figsize=(9, 6))
plt.scatter(data_2024["cost_burden"], data_2024["leaving_age"])

for _, row in data_2024.iterrows():
    plt.annotate(row["geo"], (row["cost_burden"], row["leaving_age"]),
                 textcoords="offset points", xytext=(4, 4), fontsize=8)

plt.xlabel("Young people (15-29) spending over 40% of income on housing (%)")
plt.ylabel("Average age of leaving the parental home")
plt.title("Housing cost burden vs leaving age, 2024")
plt.grid(alpha=0.3)
plt.savefig("outputs/2_scatter_cost_burden_vs_leaving_age.png", dpi=150, bbox_inches="tight")
plt.show()
# Leaving home late: datasets

Source: Eurostat. Downloaded 17 Dec 2026 through the Eurostat API (SDMX-CSV 2.0, codes only), with every row kept and nothing filtered.

Download link pattern, with `<code>` replaced by the dataset code:
`https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/data/dataflow/ESTAT/<code>/1.0?compress=false&format=csvdata&formatVersion=2.0&lang=en`

## Files

| File | Code | What it measures | Years | Rows |
|---|---|---|---|---|
| 01_yth_demo_030_age_leaving_home.csv | yth_demo_030 | Estimated average age of young people leaving the parental household | 2000–2025 | 2,331 |
| 02_ilc_lvho07a_housing_cost_overburden.csv | ilc_lvho07a | % of people spending more than 40% of disposable income on housing | 2003–2025 | 127,035 |
| 03_une_rt_a_unemployment_by_sex_age.csv | une_rt_a | Unemployment by sex and age, annual | 2003–2025 | 39,153 |
| 04_extra_ilc_lvps08_living_with_parents_18_34.csv | ilc_lvps08 | % of young adults living with their parents | 2003–2025 | 22,383 |
| 05_extra_ilc_di03_income_by_age_sex.csv | ilc_di03 | Mean and median income by age and sex | 1995–2025 | 334,308 |
| 06_extra_prc_hpi_a_house_price_index.csv | prc_hpi_a | House price index, annual | 2005–2025 | 6,114 |

## Where each one is on the Eurostat website

- **yth_demo_030:** Cross cutting topics > Children and youth > Children and youth contextual indicators
- **ilc_lvho07a:** Detailed datasets > Population and social conditions > Living conditions and welfare > Income and living conditions > Living conditions > Housing conditions > Housing cost burden
- **une_rt_a:** Detailed datasets > Population and social conditions > Labour market > Employment and unemployment (Labour force survey) > LFS main indicators > Unemployment - LFS adjusted series
- **ilc_lvps08:** Detailed datasets > Population and social conditions > Living conditions and welfare > Income and living conditions > Living conditions > Population structure
- **ilc_di03:** Detailed datasets > Population and social conditions > Living conditions and welfare > Income and living conditions > Income distribution and monetary poverty > Distribution of income
- **prc_hpi_a:** Detailed datasets > Economy and finance > Prices > Real estate prices > Residential real estate > House price and sales

## Lining the files up

Every file has the same two key columns:
- `geo`: country code
- `TIME_PERIOD`: year

The value is always in `OBS_VALUE`. Before merging on `geo` and `TIME_PERIOD`, filter each file down to one row per country and year. These are the options in each file:

| File | Filter columns and the values found in the file |
|---|---|
| 01 | sex: T (total), M, F |
| 02 | age: Y15-29, Y15-24, Y18-24 and others · sex: T/M/F · rskpovth: TOTAL, B_60 (Below 60% of median income = at risk of poverty), A_60 (Above 60%) |
| 03 | age: Y15-24, Y15-29 and others · sex: T/M/F · unit: PC_ACT (% of the labour force, the usual unemployment rate), PC_POP, THS_PER (thousands of people) |
| 04 | age: Y18-34, Y25-34 and others · sex: T/M/F |
| 05 | age: Y18-24, Y16-24 and others · sex: T/M/F · statinfo: MED_EI (median), MEAN_EI (mean) · unit: PPS (comparable across countries), EUR, NAC (national currency) |
| 06 | purchase: TOTAL, DW_NEW, DW_EXST · unit: I15_A_AVG (2015 = 100), I25_A_AVG, RCH_A_AVG (% change on the year before) |

28 countries are in all six files: AT, BE, BG, CY, CZ, DE, DK, EE, ES, FI, FR, HR, HU, IE, IT, LT, LU, LV, MT, NL, NO, PL, PT, RO, SE, SI, SK, TR.

- `EU27_2020` and `EA21` are groups of countries (the EU and the euro area), not single countries.
- Greece (`EL`) and the UK are missing from at least one file.

## Flags in OBS_FLAG

- b: break in the series
- e: estimated
- p: provisional
- u: low reliability
- d: definition differs

An empty flag means a normal value.

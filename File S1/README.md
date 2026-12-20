# File S1

Agricultural Economic Value and Climate Risk Exposure across Shifting Climate Refugia in Australia

## Contents and scope

Source register.pdf identifies the upstream products. This archive starts with derived grid arrays and regional accounts. It reproduces the reported economic comparisons, tables and graphics from those inputs. It does not download the original rasters, refit a land price model, or recreate all upstream climate and land-use processing. Spatial masks, climatic event sequences, source allocations and climate model perturbations enter as derived inputs.

## Reproduction

Expand the archive and open a terminal at its root. Use a Python 3 environment with the dependencies in requirements.txt. The plotting scripts use Times New Roman when available. Output fonts and raster sizes can vary across systems.

    python -m pip install -r requirements.txt
    python rerun.py
    python rerun.py --figures

The second command runs the analyses. The third also redraws all four figures and can be run on its own. No network access is required after dependency installation. Each run overwrites generated outputs inside the extracted directory.

## Tables and inputs

- The six printed tables are in outputs/Land Value/Analysis/Manuscript tables with their notes. Unrounded values are in outputs/Land Value/Results and work/landvalue/yields. A value in a column labelled AUD uses dollars unless millions or billions are indicated.
- Table 1 uses outputs/Ag3/Analysis/ScreenStages.csv. Work in work/ag3 evaluates distance to the coast, stage-specific extent, constraints on neighbouring cells, and the effect of admitting sparse vegetation. The maps use geographic coordinates and grid-cell centres. The distance bands start at the coast and include their lower limit.
- Tables 2 and 3 use fixed_footprint.csv, sensitivity.csv and map_checks.csv. The reference is eligible agricultural land inside the climate screen. In fixed_footprint.csv, crop_land_pct includes horticulture. Crop and grazing rates divide each sector's allocated value by its compatible hectares, including zero allocations. For a group with crop fraction u and screen-wide sector rates C and G, common_rates_per_ha equals uC + (1 − u)G. The group mean minus the overall mean equals mix_per_ha plus crop_region_per_ha and grazing_region_per_ha. These last two components weight departures of group sector rates from C and G by u and 1 − u. This decomposition depends on the chosen reference. The economic weight is gross production in five components allocated by compatible area under fixed 2020–2021 accounts. A candidate flag describes natural vegetation within a cell. Farmland may occur elsewhere in that cell. The stricter test keeps only centres of 50 m agricultural pixels lying inside 10 arc-second natural vegetation pixels, retains the original regional allocation rates, and recomputes both totals on this restricted support.
- RegionalProduction.csv, CensusComparisons.csv and TimeSeries.csv in outputs/Ag/Analysis/Economy provide the regional accounts, alternative input combinations and rolling summaries. Area and flow in the time series denote candidate farmland in square kilometres and allocated production in AUD. The stock field in work/ag/weights.npz contains normalised land value weights only. It has no dollar interpretation. Land value and gross annual output are separate accounts.
- Table 4 uses exposure_summary.csv. The annual values are in paired_years.csv. The candidate label is fixed at 1976–2000, exposure is evaluated during 2001–2025 and comparison land is standardised to the target distribution. The primary row is gross_SA2_use with no distance limit or urban exclusion. Coverage in the paper uses original_covered_pct. Each distance limit, urban exclusion and overlap test defines a separate comparison. The resampling unit is a full calendar year of observations across all locations. The main interval uses 10,000 circular block resamples of three years. Its endpoints reflect variation over years conditional on the spatial weights.
- Table 5 uses YieldModels.csv. See work/landvalue/yields/README.md for calendar, units and supporting checks. Wheat results are associations between growing-season event shares and yields. The state-level slope is never applied to the value of wheat or other production in a grid cell.
- Table 6 uses scenarios.csv. The historical comparison is in historical_exposure.csv. These values are means of fixed reference output coinciding with event conditions. They describe neither lost production nor forecast cash flows.
- The study separates the location of agricultural value from the subsequent frequency of hot and dry seasons. No coefficient converts a change of map status into damages or a decline in land prices. A zero allocation can reflect an unavailable regional item.

## Figures

The first three maps are drawn by work/ag3/carto.py. Under work/landvalue/chart, extract.py reconciles the figure records with the exposure and production tables. Fig4.py renders them. Additional panel notes accompany the source file. The original unrounded percentages determine the displayed ratios and differences.

# Figure 4. Candidate vegetation, agricultural production and subsequent exposure

## Reproduction

With the archive expanded and the economic analysis complete, run the following from its root.

    python work/landvalue/chart/extract.py
    python work/landvalue/chart/Fig4.py --out "outputs/Land Value/Figures"

The extraction script also accepts an explicit archive root as its sole positional argument. It reads outputs/Ag/Analysis/Economy/TimeSeries.csv and the fixed_footprint.csv and exposure_summary.csv tables under outputs/Land Value/Results. It writes Fig4.csv next to the two scripts. The plotting script reads only Fig4.csv and can be run on its own. Install NumPy, Matplotlib and Pillow, and make Times New Roman regular and bold available. No network connection is needed.

The outputs are a 137 × 118 mm vector PDF and an RGB PNG at 600 dpi. The plotted values are available without rounding in Fig4.csv. There are 115 rows, counting each regional segment and each component as one observation, and each paired difference with its lower and upper interval as one row.

## Reading the panels

- Panel a uses every 25-year window from 1951–1975 to 2001–2025. The x-axis gives its final year. Stacked segments show the area of qualifying natural vegetation north and south of 23.44° S in thousands of square kilometres. The southern component equals total area minus northern area.
- Panel b uses the two climate windows shown. Farmland is the share of all screened agricultural hectares in candidate cells. Gross value is the corresponding share of the screened gross value of the five agricultural components. Both denominators cover the full climate screen. Qualifying cells may contain both agricultural land and natural vegetation.
- Panel c sums reference crop production and four livestock components, expressed in billions of Australian dollars. The labels above the bars give the totals. Both b and c retain the same modern agricultural footprint and 2020–2021 reference gross production values across climate classifications. The differences therefore describe the spatial coverage of the two classifications.
- Panel d uses candidate status in 1976–2000 only. Each point is the mean annual share of reference gross production value coinciding with warm-season heat and drought in 2001–2025 for earlier candidates minus the corresponding mean share for comparison land, in percentage points (pp). Horizontal bars show the 2.5th and 97.5th percentiles of 10,000 paired circular resamples of years in blocks of three. The dashed line denotes a difference of zero. The intervals condition on the spatial assignment and economic weights.
- SA2 only compares cells within each Statistical Area Level 2. SA2 + use also requires the same agricultural land-use class. The next two rows independently limit the latter comparisons to cell-centre separations of at most 50 or 25 km. The final row retains the same area and use requirements and excludes cells with mapped urban land, without a distance restriction. Each specification has its own comparison sample. Coverage is the percentage of the entire earlier candidate gross production value represented in that specification. The table also contains unplotted alternatives using different accounts, geographic filters or weight definitions.

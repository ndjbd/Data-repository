# Wheat exposure and yield associations

## Running the analysis

Run `python work/landvalue/yields/yields.py` from the extracted archive root. The script also accepts the archive root as its sole positional argument, allowing it to run from another folder. It uses NumPy and the standard library. All tables and the map arrays are written next to the script.

## Inputs and construction

- `work/ag2/seasons.npz` gives binary events by cropping cell and sowing year, 1971 through 2021. The primary season spans April through October. A hot season exceeds the local 1971–2000 80th percentile of seasonal temperature. A dry season falls below the local 20th percentile of precipitation. A joint event meets both thresholds in the same cell and season.
- `work/ag/climate.npz` supplies the 1976–2000 candidate map. Its screening criteria differ from the crop-season event.
- `work/ag/land/grid30.npz` and `work/ag/survey/grid.npz` give agricultural areas and regional identifiers. Each cell inherits its Statistical Area Level 2 (SA2) and state from its centre. Climate observations for the wheat analysis include represented crop cells outside the vegetation screen.
- `outputs/Ag2/Analysis/WheatAreas.csv` contains 2020–2021 wheat hectares. Each SA2 is assigned the smaller of its reported hectares and available non-irrigated cropping hectares. This amount is allocated proportionally across those cropping cells. Suppressed or absent SA2 estimates receive zero weight. Hectares remain fixed in all years.
- `outputs/Ag2/Analysis/StatePanel.csv` provides production in tonnes and sown hectares for the five states, 2001 through 2021. The script divides tonnes by hectares, reconstructs area-weighted exposures and checks these against the supplied shares and hectares. A sowing year refers to its corresponding harvest.
- `outputs/Ag/Analysis/Risk/Wheat_SA4.csv` supplies the separate regional analysis.

## Interpretation of the tables

**WheatExposure.csv** shows mean annual percentages of allocated wheat hectares exposed in 1976–2000 and 2001–2021. All wheat includes earlier candidates and therefore is unsuitable as their independent comparison group. Earlier candidates include all represented wheat land selected in 1976–2000 regardless of its subsequent classification. Each state's share of its group uses the five-state group total. Coverage compares represented wheat hectares with published totals for the same states in 2020–2021. These percentages describe the weather histories of a fixed modern crop footprint. They do not reconstruct historical crop locations.

**WheatMap.npz** contains row-major grid locations in `ids`, allocated hectares in `weight`, the two joint-event frequencies as fractions in `ref` and `recent`, earlier candidate status in `early` and the state code in `st`. The state codes 1 through 5 give New South Wales, Victoria, Queensland, South Australia and Western Australia in that order.

**YieldModels.csv** gives the first weather coefficient of each specification. **YieldTerms.csv** gives all weather coefficients. Every model contains state effects and sowing-year effects. The balanced panel includes five states over 21 years. Each slope and standard error refers to a ten percentage point increase in exposed hectares as a share of the fixed state wheat area. Yield units are tonnes per hectare. Intervals use CR1 standard errors clustered by sowing year and the two-sided 95% Student t critical value with 20 degrees of freedom. CR1 accounts for the full number of linearly independent parameters, including fixed effects. The intervals are pointwise. The within R² compares the residual sum of squares with a baseline containing the same effects, trends where applicable, and observation weights, excluding the weather regressors.

- Primary estimates the association with the joint share X. State trends adds a linear trend by state, and Area WLS uses reported annual wheat hectares as observation weights. MayOct and AprSep change the crop calendar. Quartiles and 15 and 85 change the temperature and precipitation percentile pairs to 75/25 and 85/15, respectively.
- D and H give the shares meeting the dry and hot thresholds. Both include X. In X+D, the coefficient on X conditions on all dry hectares. In X+D+H, it describes the association with overlap holding both marginal shares constant. D+H omits the overlap term. These coefficients are conditional associations.
- State slopes estimates five coefficients in a single model, one for each state's joint share. The summary leaves the common slope blank. State-specific results are listed in YieldTerms.csv.

**YieldOmissions.csv** refits the primary slope after excluding one state or one sowing year. **YieldCorrelations.csv** reports pairwise correlations of shares after removing state and year means and adding back the grand mean.

**SA4Check.csv** provides a directional check using 2016 Statistical Area Level 4 boundaries and 2016–2019 sowing years. The primary specification requires at least 10,000 reported wheat hectares per regional observation. Regions represented once are removed after each sample restriction. The model includes regional and annual effects. Variants replace annual effects with state-by-year effects, exclude individual years, vary the area cutoff, omit observations flagged on production or area, or weight by reported hectares. Here exposure uses non-irrigated cropping area within the vegetation screen. The four sowing years overlap the main state panel and do not furnish an independent sample. No clustered intervals are drawn from this short regional panel.

The state and regional regressions address yield associations with growing-season weather. The regressions do not identify an effect of candidate status on yields.

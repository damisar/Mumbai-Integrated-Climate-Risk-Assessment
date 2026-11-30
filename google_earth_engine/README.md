# Google Earth Engine

The recovered original script [`Mumbai_Climate_Risk_Analysis.js`](Mumbai_Climate_Risk_Analysis.js) contains the project workflow from Phase 1 to Phase 11.1. The only code edit is removal of an identical duplicate population export at the end; analytical parameters are unchanged. Syntax checked with Node.js; Earth Engine execution has not been independently tested.

## Run

1. Open the [Earth Engine Code Editor](https://code.earthengine.google.com/) with an authorised Earth Engine account and configured Cloud project.
2. Paste the script into a new script and click Run. Examine console statistics, charts and map layers.
3. In Tasks, run the required exports to Google Drive. The script defines eight distinct raster exports: five satellite rasters at 100 m, terrain indicators at 30 m, historical flood evidence at 250 m and the native-grid GHSL population projection. The quality-filtered ward heat raster is not separately exported by this script.
4. Copy the exported files into `../data/rasters/`, preserving the filenames. Existing outputs are in `../data/rasters/` and `../animations/`.

## Methodology

- March–May 2015, 2020 and 2025 Landsat 8 L2SP scenes; scene cloud cover below 50%, QA masking and published optical/thermal scale factors.
- Median LST, NDVI and NDBI composites; common temperature mask requires at least three valid observations in every year for comparisons.
- 2025 factor analysis uses 100 m sampling (seed 42, requested 3,000 pixels); regression metrics are in-sample, not independent prediction validation.
- ESA WorldCover v200 (2021) fixed reference land cover: at least 80% built-up or tree cover in a 100 m cell. Not historical land-cover classifications.
- SRTM elevation and slope terrain scores, equal weights; JRC permanent-water mask and complementary MODIS flood event evidence. Terrain susceptibility and observed event fraction are not flood probabilities.
- GHSL 2025 projected population counts exported on their native grid.

See [data sources](../data/README.md) for asset identifiers and remaining provenance checks.

# Package validation

- Original GEE JavaScript: Node.js syntax checked; one identical duplicate population export removed. Earth Engine runtime not tested.
- Original notebook: executed in the previous packaging step with the same final CSV; all five plots regenerated. The CSV and final GeoPackage are unchanged in this update.
- Six PyQGIS scripts pass Python AST parsing; two scripts received only repository-relative raster lookup additions. QGIS runtime is not installed here.
- All nine rasters read successfully with rasterio; all GeoPackages passed SQLite integrity checks, and all ward vector layers have 24 unique expected ward codes and non-null geometries.
- Portable QGZ: ZIP integrity checked; all 17 layer entries and five layouts retained; every file-backed layer, layer-tree and layout/theme source resolves to a supplied file and any explicit layer name exists. Original temporary Zonal Statistics layer points to the schema-equivalent saved validated-temperature GeoPackage; actual original scratch contents and GUI rendering not verified.
- Independently recomputed primary and alternative vulnerability scores from the Phase 12 table and matched all 24 final ward values (absolute tolerance 1e-12). Executed the pure numerical Phase 13 calculation from the original script and matched all five scenario scores and ranks, plus final CSV risk scores (absolute tolerance 1e-12).
- Exact duplicate hashes verified for final GeoPackage and 100 m temperature TIFF. Coarse 100 × 100-pixel raster omitted; not used in final project.
- Original presentation and lecture files excluded. Original source terms, boundary provenance, and publication permissions still require review.

## Raster inventory

| File | Bands | Dimensions | CRS | Pixel size (m) |
|---|---:|---|---|---|
| `Mumbai_Flood_Terrain_Indicators.tif` | 5 | 826 × 1524 | EPSG:32643 | 30 × 30 |
| `Mumbai_Historical_Flood_Evidence.tif` | 3 | 100 × 184 | EPSG:32643 | 250 × 250 |
| `Mumbai_LST_2025.tif` | 1 | 249 × 458 | EPSG:32643 | 100 × 100 |
| `Mumbai_LST_2025_Quality_Filtered_100.tif` | 1 | 249 × 458 | EPSG:32643 | 100 × 100 |
| `Mumbai_LST_Change_2015_2025.tif` | 1 | 249 × 458 | EPSG:32643 | 100 × 100 |
| `Mumbai_NDBI_2025.tif` | 1 | 249 × 458 | EPSG:32643 | 100 × 100 |
| `Mumbai_NDVI_2025.tif` | 1 | 249 × 458 | EPSG:32643 | 100 × 100 |
| `Mumbai_Population_2025.tif` | 1 | 332 × 497 | ESRI:54009 | 100 × 100 |
| `Mumbai_Valid_Observations_2025.tif` | 1 | 249 × 458 | EPSG:32643 | 100 × 100 |

## Vector inventory

| File | Features | CRS |
|---|---:|---|
| `Mumbai_Ward_Heat_Flood_2025.gpkg` | 24 | EPSG:4326 |
| `Mumbai_Ward_Heat_Flood_Population_2025.gpkg` | 24 | EPSG:4326 |
| `Mumbai_Ward_Heat_Flood_Population_Vulnerability.gpkg` | 24 | EPSG:4326 |
| `Mumbai_Ward_Integrated_Climate_Risk.gpkg` | 24 | EPSG:4326 |
| `Mumbai_Ward_Temperature_2025.gpkg` | 24 | EPSG:4326 |
| `Mumbai_Ward_Temperature_Validated_2025.gpkg` | 24 | EPSG:4326 |
| `Mumbai_Ward_Temperature_Validated_2025_v2.gpkg` | 24 | EPSG:4326 |
| `Mumbai_Administrative_Wards.geojson` | 24 | EPSG:4326 |
| `Mumbai_Administrative_Wards_Derived.geojson` | 24 | EPSG:4979 |

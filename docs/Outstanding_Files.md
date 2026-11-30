# Outstanding original files

The following files were not present in the accessible project uploads. They are required to reproduce the original geospatial pipeline completely. Do not confuse the derived boundary export with the original input.

**Highest priority**

- `google_earth_engine/Mumbai_Climate_Risk_Analysis.js` — complete saved GEE JavaScript.
- `qgis/Mumbai_Integrated_Climate_Risk.qgz` — original project (including all layouts).
- `data/Mumbai_Administrative_Wards.geojson` — original boundary input and provenance.
- `data/rasters/Mumbai_LST_2025_Quality_Filtered_100.tif` — quality-filtered heat raster.
- `data/rasters/Mumbai_Flood_Terrain_Indicators.tif` — five-band terrain raster.
- `data/rasters/Mumbai_Historical_Flood_Evidence.tif` — three-band historical flood raster.
- `data/rasters/Mumbai_Population_2025.tif` — native-grid population raster.

**Intermediate QGIS GeoPackages (if available)**

- `Mumbai_Ward_Temperature_2025.gpkg`
- `Mumbai_Ward_Temperature_Validated_2025.gpkg`
- `Mumbai_Ward_Temperature_Validated_2025_v2.gpkg`
- `Mumbai_Ward_Heat_Flood_2025.gpkg`
- `Mumbai_Ward_Heat_Flood_Population_2025.gpkg`
- `Mumbai_Ward_Heat_Flood_Population_Vulnerability.gpkg`

Also provide any other files referenced by the original `.qgz` or original GEE script. The existing final GeoPackage and CSV are already included; no need to resend those. Source IDs, licenses, and the original project dependencies must be verified before public release.

The optional academic report is included for local use, but `.gitignore` excludes it from normal Git staging until the group authorises publication. No PowerPoint or lecture material is included.

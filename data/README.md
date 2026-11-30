# Data inventory and provenance

| File / group | Provenance and role |
|---|---|
| `Mumbai_Ward_Integrated_Climate_Risk.csv` | Original final 24 × 26 ward results; input to notebook |
| `Mumbai_Ward_Integrated_Climate_Risk.gpkg` | Original final spatial results (24 features, EPSG:4326) |
| `Mumbai_Administrative_Wards.geojson` | Recovered original 24-ward geometry input (EPSG:4326) |
| `Mumbai_Administrative_Wards_Derived.geojson` | Newly extracted ward geometry and stripped ward identifiers from the final GeoPackage; not the original boundary dataset |
| `rasters/Mumbai_LST_2025.tif` | Original supplied GEE surface temperature export |
| `rasters/Mumbai_LST_Change_2015_2025.tif` | Original supplied change raster |
| `rasters/Mumbai_NDVI_2025.tif` | Original supplied vegetation index raster |
| `rasters/Mumbai_NDBI_2025.tif` | Original supplied built-up index raster |
| `rasters/Mumbai_Valid_Observations_2025.tif` | Original supplied valid observation count raster |
| `GEE_Original_Chart_Export.csv` | Original chart data export, kept without modification |

| `rasters/Mumbai_LST_2025_Quality_Filtered_100.tif` | Original final 100 m quality-filtered heat raster |
| `rasters/Mumbai_Flood_Terrain_Indicators.tif` | Original five-band terrain export (30 m) |
| `rasters/Mumbai_Historical_Flood_Evidence.tif` | Original three-band historical flood export (250 m) |
| `rasters/Mumbai_Population_2025.tif` | Original GHSL native-grid population export (100 m, ESRI:54009) |
| Six intermediate `Mumbai_Ward_*.gpkg` files | Original saved stages for temperature, heat/flood, exposure and vulnerability |
| `Mumbai_Social_Vulnerability_2011_Inputs.csv` | Exact 24-ward DATA table extracted from original Phase 12 script; historical municipal and IIPS inputs |

### Documented sources

- USGS Landsat 8 Collection 2 Level 2 surface temperature and optical data, March–May 2015, 2020 and 2025, as documented in the project report. [USGS Landsat Collection 2](https://www.usgs.gov/landsat-missions/landsat-collection-2)
- ESA WorldCover 2021: `ESA/WorldCover/v200` (fixed reference land cover).
- Landsat 8: `LANDSAT/LC08/C02/T1_L2` (L2SP).
- Terrain: `USGS/SRTMGL1_003` (elevation; slope derived in GEE; 30 m export).
- Permanent water: `JRC/GSW1_4/GlobalSurfaceWater` (seasonality = 12).
- Historical flood observations: `GLOBAL_FLOOD_DB/MODIS_EVENTS/V1` (250 m export).
- Projected population: `JRC/GHSL/P2023A/GHS_POP/2025` (native projection and transform preserved).
- These exact asset identifiers are confirmed from the recovered source code; the catalogue availability and redistribution terms have not been independently verified.
- Historical vulnerability: MCGM Sankalan FAQ, Census section Q2 and Q3 (2011) and IIPS HWS report, Table 1, as referenced in `../qgis/scripts/phase_12_ward_social_vulnerability.py`.
  - MCGM: https://www.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/FAQ/SANKALAN%20FAQ%20-ENGLISH%20COPY-%20MCGM%20MUMBAI.pdf
  - IIPS: https://www.iipsindia.ac.in/sites/default/files/project_report/Final-HWS-Report.pdf
- Ward geometry: original project notes cite DataMeet; exact original source, boundary vintage and applicable attribution/licence need confirmation before redistribution. The derived GeoJSON inherits any applicable source-data conditions.
- Policy context: [Mumbai Climate Action Plan](https://mcap.mcgm.gov.in/).

These entries describe the existing project documentation; upstream links and licences have not been independently reverified; GEE IDs are transcribed from the recovered script. Keep data and derived outputs private pending publication clearance.

Duplicate handling: the uploaded `..._100m.tif` is byte-identical to `..._100.tif`; the re-uploaded final `(1).gpkg` is byte-identical to the already committed final file. The earlier 100 × 100-pixel quality-filtered raster has non-100 m pixels (249 × 458 m) and is not referenced by the final project; it is excluded.

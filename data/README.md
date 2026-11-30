# Data inventory and provenance

| File / group | Provenance and role |
|---|---|
| `Mumbai_Ward_Integrated_Climate_Risk.csv` | Original final 24 × 26 ward results; input to notebook |
| `Mumbai_Ward_Integrated_Climate_Risk.gpkg` | Original final spatial results (24 features, EPSG:4326) |
| `Mumbai_Administrative_Wards_Derived.geojson` | Newly extracted ward geometry and stripped ward identifiers from the final GeoPackage; not the original boundary dataset |
| `rasters/Mumbai_LST_2025.tif` | Original supplied GEE surface temperature export |
| `rasters/Mumbai_LST_Change_2015_2025.tif` | Original supplied change raster |
| `rasters/Mumbai_NDVI_2025.tif` | Original supplied vegetation index raster |
| `rasters/Mumbai_NDBI_2025.tif` | Original supplied built-up index raster |
| `rasters/Mumbai_Valid_Observations_2025.tif` | Original supplied valid observation count raster |
| `GEE_Original_Chart_Export.csv` | Original chart data export, kept without modification |

### Documented sources

- USGS Landsat 8 Collection 2 Level 2 surface temperature and optical data, March–May 2015, 2020 and 2025, as documented in the project report. [USGS Landsat Collection 2](https://www.usgs.gov/landsat-missions/landsat-collection-2)
- ESA WorldCover 2021 is cited in the project presentation for land-cover context. Confirm exact GEE asset in the original script.
- Terrain (30 m), historical flood event observations (250 m), and 2025 gridded population estimates (native 100 m World Mollweide): exact upstream dataset identifiers still need confirmation from the GEE script.
- Historical vulnerability: MCGM Sankalan FAQ, Census section Q2 and Q3 (2011) and IIPS HWS report, Table 1, as referenced in `../qgis/scripts/phase_12_ward_social_vulnerability.py`.
  - MCGM: https://www.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/FAQ/SANKALAN%20FAQ%20-ENGLISH%20COPY-%20MCGM%20MUMBAI.pdf
  - IIPS: https://www.iipsindia.ac.in/sites/default/files/project_report/Final-HWS-Report.pdf
- Ward geometry: original project notes cite DataMeet; exact original source, boundary vintage and applicable attribution/licence need confirmation before redistribution. The derived GeoJSON inherits any applicable source-data conditions.
- Policy context: [Mumbai Climate Action Plan](https://mcap.mcgm.gov.in/).

These entries describe the existing project documentation; upstream links, licences and data IDs have not been independently reverified during packaging. Keep data and derived outputs private pending publication clearance.

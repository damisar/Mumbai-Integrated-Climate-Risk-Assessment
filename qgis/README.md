# QGIS workflow

The original six PyQGIS scripts are preserved unchanged. They run in the QGIS Python console, not ordinary Jupyter Python, and use existing loaded layers and specific intermediate fields. Some scripts expect QGIS 4.x / Qt6. The saved original QGIS project is not available in this package.

| Script | Expected input / purpose |
|---|---|
| `phase_9_5_3_heat_hazard.py` | Validated temperature ward GeoPackage with quality-filtered LST statistics and required existing fields |
| `phase_10_5_ward_flood_assessment.py` | Validated temperature ward layer plus flood terrain and historical evidence TIFFs |
| `phase_11_3_population_exposure.py` | Heat/flood ward layer plus native-grid population TIFF |
| `phase_12_ward_social_vulnerability.py` | Heat/flood/population ward layer; historical census table embedded in script |
| `phase_13_integrated_climate_risk.py` | Phase 12 vulnerability layer; saves final GeoPackage and CSV |
| `phase_15_automated_thematic_maps.py` | Existing integrated-risk print layout and styled intermediate layers; duplicates and exports thematic layouts |

For viewing, load the supplied final GeoPackage in QGIS and style by one of its existing class fields. To rerun the upstream workflow, recover the original saved `.qgz`, original boundaries, missing rasters and intermediate layers listed in `../docs/Outstanding_Files.md`. Reconnect relative paths after copying. No PyQGIS execution was tested in the packaging environment.

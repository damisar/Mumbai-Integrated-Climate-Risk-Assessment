# QGIS workflow

Open `Mumbai_Integrated_Climate_Risk.qgz` with a compatible QGIS version (original project metadata: QGIS 4.2.3). It retains five original print layouts and 17 layer entries. All file references use `../data/` and `../data/rasters/`. The unsaved memory layer named Zonal Statistics was repointed to the schema-equivalent saved `Mumbai_Ward_Temperature_Validated_2025.gpkg`; its transient original contents could not be independently recovered. Original layer IDs and layout definitions are retained. The project is supplied as a portable XML-level adaptation, not a live-QGIS-tested file.

## Local verification before committing

1. Extract the update into the existing repository (merge folders, replace updated files).
2. Open `qgis/Mumbai_Integrated_Climate_Risk.qgz` from the repository. Confirm no missing-layer dialog, all ward/raster layers load, and the five layouts render. Inspect the integrated-risk legend and ward labels. If QGIS reports a version incompatibility, use a compatible installation.
3. For reruns, make a working copy of the repository; scripts create additional versioned GeoPackages or layouts. Select the input layer in the Layers panel and execute the whole script in the QGIS Python console, e.g. `exec(open(r"PATH_TO_SCRIPT", encoding="utf-8").read())`. Confirm each phase succeeds. Existing generated inputs are supplied, so viewing does not require reruns.

| Phase | Input and output |
|---|---|
| 9.5.3 | Validated temperature v2; populate heat ranks/classes |
| 10.5 | Heat-ranked validated v2 + terrain and historical flood TIFFs → heat/flood wards |
| 11.3 | Heat/flood wards + native-grid population TIFF → exposure |
| 12 | Heat/flood/population wards + embedded 2011 census table → vulnerability |
| 13 | Vulnerability layer → integrated risk and sensitivity CSV/GeoPackage |
| 15 | Integrated-risk layout and styled component layers → thematic map exports |

The earlier manual QGIS steps that produced the quality-filtered heat raster and initial zonal statistics are represented by their recovered outputs; exact GUI history is not supplied. The six scripts retain their original analytical calculations. Phases 10.5 and 11.3 now additionally search the sibling `rasters/` subfolder for their inputs, avoiding unnecessary file dialogs. Full PyQGIS execution has not been tested here. See [validation](../docs/Validation.md).

# Package validation

- The original CSV contains 24 rows and 26 columns, with no missing values. The integrated risk formula was checked numerically.
- The original GeoPackage contains 24 ward features; its integrated risk scores agree with the CSV by ward.
- The six original PyQGIS scripts pass Python syntax parsing, but have not been executed inside QGIS in this environment.
- The packaged Jupyter Notebook was executed from `notebooks/` in Python 3.13 using the pinned scientific library versions in `requirements.txt`. All code cells completed, and five plots were regenerated. Temporary generated plots were removed from the ZIP; original exported figures remain unchanged.
- All five supplied satellite GeoTIFFs were opened successfully. Original upstream GEE code and the saved QGIS project are missing, so full spatial pipeline reproduction is not verified.
- The GeoJSON is derived from the supplied final GeoPackage; the original geometry source is still pending.
- The ZIP contains no PowerPoint files or lecture notes. The optional report is for local review and excluded from normal Git staging.

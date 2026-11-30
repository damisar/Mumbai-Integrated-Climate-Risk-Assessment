# Mumbai Integrated Climate Risk Assessment

A ward-level urban climate risk screening project combining Google Earth Engine (GEE), QGIS and Python. It evaluates relative heat hazard, terrain-based flood susceptibility, population density and historical social vulnerability across 24 administrative wards of Mumbai, India.

![Integrated climate risk map](maps/Mumbai_Integrated_Climate_Risk.png)

## Key findings

| Indicator | Result |
|---|---:|
| Wards assessed | 24 |
| Mean ward-level land surface temperature | 40.38 °C |
| Minimum–maximum ward mean LST | 37.58–44.20 °C |
| Mean integrated risk score | 0.446 |
| Highest relative integrated risk | L (0.705) |
| Lowest relative integrated risk | T (0.081) |
| Sensitivity scenarios | 5 |
| Wards consistently in the top six | L, E, G/N, B, H/E |

Ward L (Kurla and nearby neighbourhoods) ranks first under all five scenarios. Heat and flood scores have a weak positive Pearson association (r ≈ 0.24). The assessment is intended to prioritise further local investigation, not to predict losses or actual disaster probabilities.

## Workflow and methodology

1. **GEE:** seasonal Landsat surface temperature and optical indices (NDVI/NDBI), multiyear LST comparison, raster exports, terrain and historical flood evidence, and gridded population.
2. **QGIS:** ward-level aggregation, data quality checks, terrain flood susceptibility, population density, historical vulnerability indicators, normalisation and integrated risk rankings.
3. **Python:** check the final dataset, compute descriptive statistics, produce comparative charts and examine ranking sensitivity. The notebook reads the existing ward results, rather than rerunning the upstream spatial models.

The implemented additive model is:

- `Hazard (H) = (Heat_Score + Flood_Score) / 2`
- `Risk (R) = (Hazard + Exposure_Score + Vulnerability_Score) / 3`

Heat and flood scores are min–max normalised across wards. Population exposure represents relative population density. Historical vulnerability combines normalised child share, non-literacy (age 7+) and settlement population share using 2011 indicators. Four rank-based classes each contain six wards. The sensitivity scenarios are baseline, alternative settlement source, heat 70%, flood 70%, and combined hazard 50% (with exposure and vulnerability 25% each).

![Risk ranking](figures/01_Integrated_Climate_Risk_Ranking.png)

## Repository contents

| Directory | Contents |
|---|---|
| `google_earth_engine/` | Recovered GEE JavaScript (Phases 1–11.1), chart export and run instructions |
| `qgis/` | Recovered portable `.qgz` (five layouts) and six PyQGIS processing scripts |
| `data/` | Final ward CSV and GeoPackage, original and derived ward geometries, six intermediate GeoPackages, nine rasters, historical vulnerability inputs |
| `notebooks/` | Statistical analysis notebook with portable paths |
| `maps/` | Five original thematic maps |
| `figures/` | Five original statistical figures |
| `animations/` | Satellite animation (MP4 and GIF), QGIS thematic map sequence (MP4) |
| `docs/` | Optional academic report (local-only by default), remaining verification tasks and validation notes |

## Reproduce the statistical analysis

Use Python 3.13 (the version used to test this package; the original notebook metadata recorded Python 3.14). From the repository root in Git Bash:

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
jupyter lab
```

Open `notebooks/Mumbai_Climate_Risk_Statistical_Analysis.ipynb`, choose the appropriate Python kernel and run all cells. Regenerated plots go into `figures/generated/` so the supplied original exports remain untouched. The notebook can also be opened from the `notebooks/` directory.

## Reproduce the satellite analysis

Open the [GEE script](google_earth_engine/Mumbai_Climate_Risk_Analysis.js) in the Earth Engine Code Editor. Follow the [GEE run and export instructions](google_earth_engine/README.md).

## View spatial results

Open [`qgis/Mumbai_Integrated_Climate_Risk.qgz`](qgis/Mumbai_Integrated_Climate_Risk.qgz) in a compatible QGIS installation. The original five layouts and 17 layer entries are retained, with repository-relative sources. The former temporary Zonal Statistics layer points to its schema-equivalent saved validated-temperature layer. The final GeoPackage uses EPSG:4326; the project uses EPSG:32643. Follow [QGIS notes](qgis/README.md) for the local opening test and phase sequence.

## Sources, limitations and publication

See [data sources](data/README.md) and [outstanding files](docs/Outstanding_Files.md). The recovered GEE script is included and syntax-checked; Earth Engine execution is not independently verified. All saved QGIS file dependencies are included. File-path and numerical checks pass; live QGIS opening, upstream geospatial reruns, original manual temperature preparation, and GEE execution remain to be verified. Historical vulnerability data are not current measurements; LST is not air temperature; terrain susceptibility is not a flood probability; population density is not a count of exposed individuals. Sensitivity intervals are scenario ranges, not confidence intervals. The score is a relative screening index.

This is a group academic project. Keep the repository private until collaborators agree, academic submission requirements are satisfied, and third-party data/visual redistribution rights and attributions are verified. No software or data licence is asserted here. Do not commit credentials, private local paths, lecture slides or the final presentation. The optional report is ignored by default pending review.

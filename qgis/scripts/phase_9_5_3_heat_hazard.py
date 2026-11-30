# Mumbai Integrated Climate Risk Analysis
# Phase 9.5.3: populate six existing ward-level indicators.
# Run as a complete script inside QGIS, not line by line.
from math import isfinite
from qgis.core import (QgsProject, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsGeometry, QgsVariantUtils)
from qgis.utils import iface


def populate_heat_indicators():
    layer = iface.activeLayer()
    expected = 'mumbai_ward_temperature_validated_2025_v2.gpkg'
    if layer is None or layer.source().split('|')[0].replace('\\', '/').rsplit('/', 1)[-1].lower() != expected:
        raise RuntimeError('Select Mumbai_Ward_Temperature_Validated_2025_v2 in the Layers panel first.')
    if layer.isEditable():
        raise RuntimeError('Save and close any existing editing session before running this script.')

    names = ['Ward_Area_km2', 'Retention_pct', 'Coverage_pct',
             'LST_Delta_C', 'Heat_Rank', 'Heat_Class']
    required = names + ['Name', 'LST_count', 'LST_mean', 'QLST_count', 'QLST_mean']
    missing = [n for n in required if layer.fields().indexFromName(n) < 0]
    if missing:
        raise RuntimeError(f'Missing fields: {missing}')
    indexes = [layer.fields().indexFromName(n) for n in names]

    features = list(layer.getFeatures())
    if len(features) != 24:
        raise RuntimeError(f'Expected 24 wards, found {len(features)}.')
    for f in features:
        if any(QgsVariantUtils.isNull(f[n]) for n in required[6:]):
            raise RuntimeError(f'Missing input data in feature {f.id()}.')
    features.sort(key=lambda f: (-float(f['QLST_mean']), str(f['Name'])))
    transform = QgsCoordinateTransform(layer.crs(),
        QgsCoordinateReferenceSystem('EPSG:32643'), QgsProject.instance())

    # Compute and check all values before starting any edits.
    updates = {}
    coverage_flags = []
    for rank, f in enumerate(features, 1):
        geom = QgsGeometry(f.geometry())
        geom.transform(transform)
        area = geom.area()
        original = float(f['LST_count'])
        filtered = float(f['QLST_count'])
        mean = float(f['QLST_mean'])
        before = float(f['LST_mean'])
        if not all(isfinite(x) for x in (area, original, filtered, mean, before)) or area <= 0 or not 0 < filtered <= original:
            raise RuntimeError(f'Invalid input data for ward {f["Name"]}.')
        coverage = 100 * filtered * 10000 / area
        category = ('Very High' if rank <= 6 else 'High' if rank <= 12
                    else 'Moderate' if rank <= 18 else 'Low')
        values = [round(area / 1e6, 3), round(100 * filtered / original, 2),
                  round(coverage, 2), round(mean - before, 3), rank, category]
        updates[f.id()] = dict(zip(indexes, values))
        if coverage > 100:
            coverage_flags.append(str(f['Name']))

    if not layer.startEditing():
        raise RuntimeError('QGIS could not start editing the GeoPackage.')
    try:
        for fid, values in updates.items():
            if not layer.changeAttributeValues(fid, values):
                raise RuntimeError(f'QGIS could not update feature {fid}.')
        if not layer.commitChanges():
            raise RuntimeError('Commit failed: ' + '; '.join(layer.commitErrors()))
    except Exception:
        if layer.isEditable():
            layer.rollBack()
        raise

    # Read the saved values back; no success message unless verification passes.
    saved = list(layer.getFeatures())
    if len(saved) != 24 or any(QgsVariantUtils.isNull(f[n]) for f in saved for n in names):
        raise RuntimeError('Post-save verification failed: missing ward or indicator value.')
    if sorted(int(f['Heat_Rank']) for f in saved) != list(range(1, 25)):
        raise RuntimeError('Post-save verification failed: unexpected ranks.')
    layer.triggerRepaint()
    print('SUCCESS: 24 wards updated and saved.')
    print('All six indicator fields populated.')
    print('Estimated coverage above 100% (review):', coverage_flags or 'None')
    print('Five hottest wards:')
    for f in sorted(saved, key=lambda f: int(f['Heat_Rank']))[:5]:
        print(f['Heat_Rank'], f['Name'], round(float(f['QLST_mean']), 2), 'C')
    iface.showAttributeTable(layer)


populate_heat_indicators()

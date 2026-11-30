"""Phase 10.5: ward flood statistics for the Mumbai climate risk project.
Run as a complete script inside QGIS, not line by line.
Creates a new GeoPackage; does not edit the source heat layer.
"""
from pathlib import Path
import math
from collections import Counter
import processing
from qgis.core import (
    QgsProject, QgsVectorLayer, QgsRasterLayer, QgsProcessingContext,
    QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsGeometry,
    QgsField, QgsVectorFileWriter, QgsFillSymbol, QgsRendererCategory,
    QgsCategorizedSymbolRenderer, QgsVariantUtils
)
from qgis.PyQt.QtCore import QMetaType
from qgis.PyQt.QtWidgets import QFileDialog


def run_flood_assessment():
    project = QgsProject.instance()
    heat_file = 'Mumbai_Ward_Temperature_Validated_2025_v2.gpkg'
    candidates = [l for l in project.mapLayers().values()
                  if isinstance(l, QgsVectorLayer)
                  and Path(l.source().split('|')[0]).name.lower() == heat_file.lower()]
    if not candidates:
        raise RuntimeError('Open the QGIS project containing ' + heat_file)
    active = iface.activeLayer()
    heat = active if active in candidates else candidates[0]
    if not heat.isValid() or heat.featureCount() != 24 or heat.isEditable():
        raise RuntimeError('The heat layer must have 24 wards and no active edits.')
    required = {'Name', 'QLST_mean', 'Heat_Rank', 'Heat_Class', 'Ward_Area_km2'}
    if not required.issubset(heat.fields().names()):
        raise RuntimeError('Missing heat fields: ' + str(required - set(heat.fields().names())))
    if any(QgsVariantUtils.isNull(f['Heat_Rank']) or QgsVariantUtils.isNull(f['Heat_Class'])
           for f in heat.getFeatures()):
        raise RuntimeError('The heat ranking is not populated for every ward.')
    folder = Path(heat.source().split('|')[0]).parent
    crs = QgsCoordinateReferenceSystem('EPSG:32643')

    def get_raster(stem, bands, resolution):
        filename = stem + '.tif'
        loaded = [l for l in project.mapLayers().values() if isinstance(l, QgsRasterLayer)
                  and Path(l.source()).name.lower() == filename.lower()]
        if loaded:
            raster = loaded[0]
        else:
            local = folder / filename
            if not local.is_file() and (folder / "rasters" / filename).is_file():
                local = folder / "rasters" / filename
            if not local.is_file():
                chosen, _ = QFileDialog.getOpenFileName(
                    iface.mainWindow(), 'Select ' + filename, str(folder), 'GeoTIFF (*.tif *.tiff)')
                if not chosen:
                    raise RuntimeError('File selection cancelled: ' + filename)
                local = Path(chosen)
            if local.name.lower() != filename.lower():
                raise RuntimeError('Expected ' + filename + ', selected ' + local.name)
            raster = QgsRasterLayer(str(local), stem)
        if not raster.isValid() or raster.bandCount() != bands:
            raise RuntimeError('Invalid raster or unexpected band count: ' + filename)
        if raster.crs() != crs or any(abs(v-resolution) > 0.01 for v in
                  (abs(raster.rasterUnitsPerPixelX()), abs(raster.rasterUnitsPerPixelY()))):
            raise RuntimeError('Unexpected CRS or pixel size: ' + filename)
        provider = raster.dataProvider()
        for band in range(1, bands+1):
            if not provider.sourceHasNoDataValue(band) or provider.sourceNoDataValue(band) != -9999:
                raise RuntimeError('Expected NoData -9999 for ' + filename + ', band ' + str(band))
        if not loaded:
            project.addMapLayer(raster)
        print(f'Checked {filename}: {bands} bands, {resolution} m, EPSG:32643, NoData -9999')
        return raster

    terrain = get_raster('Mumbai_Flood_Terrain_Indicators', 5, 30)
    history = get_raster('Mumbai_Historical_Flood_Evidence', 3, 250)

    context = QgsProcessingContext()
    context.setProject(project)
    current = heat
    # Normalized elevation/slope scores are already included in FSI;
    # do not duplicate them as separate ward indicators.
    jobs = [
        (terrain, 1, 'Elev_', [0, 2]),
        (terrain, 2, 'Slope_', [0, 2]),
        (terrain, 5, 'FSI_', [0, 2, 5, 6]),
        (history, 1, 'HistFlood_', [0, 2]),
        (history, 2, 'HistObs_', [0, 2]),
        (history, 3, 'HistFrac_', [0, 2]),
    ]
    for raster, band, prefix, stats in jobs:
        result = processing.run('native:zonalstatisticsfb', {
            'INPUT': current, 'INPUT_RASTER': raster, 'RASTER_BAND': band,
            'COLUMN_PREFIX': prefix, 'STATISTICS': stats, 'OUTPUT': 'memory:'
        }, context=context)['OUTPUT']
        if isinstance(result, str):
            result = context.getMapLayer(result)
        if not isinstance(result, QgsVectorLayer) or not result.isValid() or result.featureCount() != 24:
            raise RuntimeError('Zonal statistics failed: ' + prefix)
        if prefix + 'mean' not in result.fields().names() or prefix + 'count' not in result.fields().names():
            raise RuntimeError('Missing expected fields: ' + prefix)
        current = result
        print('Calculated ' + prefix + ' statistics for 24 wards.')

    def number(value):
        if QgsVariantUtils.isNull(value):
            return None
        value = float(value)
        return value if math.isfinite(value) else None

    features = list(current.getFeatures())
    names = [str(f['Name']) for f in features]
    if len(set(names)) != 24:
        raise RuntimeError('Ward identifiers are not unique.')
    for f in features:
        score = number(f['FSI_mean'])
        count = number(f['FSI_count'])
        if score is None or not 0 <= score <= 1 or count is None or count <= 0:
            raise RuntimeError('Missing or out-of-range FSI for ward ' + str(f['Name']))
        for key in ('FSI_min', 'FSI_max', 'HistFrac_mean'):
            value = number(f[key])
            if value is not None and not 0 <= value <= 1:
                raise RuntimeError(f'Out-of-range {key} for ward {f["Name"]}')
    ranked = sorted(features, key=lambda f: (-float(f['FSI_mean']), str(f['Name'])))
    transform = QgsCoordinateTransform(current.crs(), crs, project)
    fields = [QgsField('Flood_Cover_pct', QMetaType.Type.Double),
              QgsField('Hist_Cover_pct', QMetaType.Type.Double),
              QgsField('Flood_Rank', QMetaType.Type.Int),
              QgsField('Flood_Class', QMetaType.Type.QString)]
    if not current.startEditing():
        raise RuntimeError('Cannot start editing the new temporary result.')
    try:
        for field in fields:
            if not current.addAttribute(field):
                raise RuntimeError('Cannot add field ' + field.name())
        current.updateFields()
        for rank, f in enumerate(ranked, 1):
            geometry = QgsGeometry(f.geometry())
            geometry.transform(transform)
            area = geometry.area()
            if area <= 0:
                raise RuntimeError('Invalid area for ' + str(f['Name']))
            hc = number(f['HistFrac_count']) or 0
            values = {
                'Flood_Cover_pct': round(100 * float(f['FSI_count']) * 900 / area, 2),
                'Hist_Cover_pct': round(100 * hc * 62500 / area, 2),
                'Flood_Rank': rank,
                'Flood_Class': ('Very High' if rank <= 6 else 'High' if rank <= 12
                                else 'Moderate' if rank <= 18 else 'Low')
            }
            for name, value in values.items():
                if not current.changeAttributeValue(f.id(), current.fields().indexFromName(name), value):
                    raise RuntimeError(f'Failed to update {name} for {f["Name"]}')
        if not current.commitChanges():
            raise RuntimeError('Commit failed: ' + '; '.join(current.commitErrors()))
    except Exception:
        if current.isEditable():
            current.rollBack()
        raise

    # Do not overwrite any existing output.
    output = folder / 'Mumbai_Ward_Heat_Flood_2025.gpkg'
    version = 2
    while output.exists():
        output = folder / f'Mumbai_Ward_Heat_Flood_2025_v{version}.gpkg'
        version += 1
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = 'GPKG'
    options.layerName = 'Mumbai_Ward_Heat_Flood_2025'
    written = QgsVectorFileWriter.writeAsVectorFormatV3(current, str(output), project.transformContext(), options)
    if written[0] != QgsVectorFileWriter.NoError:
        raise RuntimeError('GeoPackage export failed: ' + str(written))
    final = QgsVectorLayer(str(output) + '|layername=Mumbai_Ward_Heat_Flood_2025', output.stem, 'ogr')
    if not final.isValid() or final.featureCount() != 24:
        raise RuntimeError('Could not reload the output GeoPackage.')
    saved = list(final.getFeatures())
    if any(QgsVariantUtils.isNull(f[k]) for f in saved for k in
           ('Heat_Rank','Heat_Class','FSI_mean','Flood_Rank','Flood_Class','Flood_Cover_pct','Hist_Cover_pct')):
        raise RuntimeError('Saved output contains missing required indicators.')
    if sorted(int(f['Flood_Rank']) for f in saved) != list(range(1,25)):
        raise RuntimeError('Saved flood ranking is incomplete.')
    if Counter(str(f['Flood_Class']) for f in saved) != Counter({'Very High':6,'High':6,'Moderate':6,'Low':6}):
        raise RuntimeError('Saved flood classes are incomplete.')

    project.addMapLayer(final)
    iface.setActiveLayer(final)
    print('\nPHASE 10.5 COMPLETED — 24 wards saved')
    print('Output:', output)
    print('Flood class counts:', dict(Counter(str(f['Flood_Class']) for f in saved)))
    print('Five highest terrain susceptibility wards:')
    for f in sorted(saved, key=lambda f: int(f['Flood_Rank']))[:5]:
        print(f['Flood_Rank'], f['Name'], round(float(f['FSI_mean']), 4))
    print('Estimated terrain coverage range:', min(f['Flood_Cover_pct'] for f in saved),
          'to', max(f['Flood_Cover_pct'] for f in saved), '%')
    print('Coverage estimates >100% (review boundary pixels):',
          [f['Name'] for f in saved if f['Flood_Cover_pct'] > 100 or f['Hist_Cover_pct'] > 100])
    print('Wards without qualified historical observations:',
          [f['Name'] for f in saved if number(f['HistFrac_mean']) is None])
    print('Historical fraction is NOT annual flood probability.')
    # Style is optional and cannot invalidate the saved analytical result.
    try:
        categories = []
        for label, colour in [('Very High','#08306B'), ('High','#2171B5'),
                              ('Moderate','#6BAED6'), ('Low','#DEEBF7')]:
            symbol = QgsFillSymbol.createSimple({'color':colour, 'outline_color':'#333333', 'outline_width':'0.2'})
            categories.append(QgsRendererCategory(label, symbol, label))
        final.setRenderer(QgsCategorizedSymbolRenderer('Flood_Class', categories))
        final.triggerRepaint()
    except Exception as exc:
        print('Optional map styling not applied:', exc)
    iface.showAttributeTable(final)

run_flood_assessment()

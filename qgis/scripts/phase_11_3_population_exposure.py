# Phase 11.3 | Mumbai ward-level population exposure (GHSL 2025)
# Run inside the QGIS Python console, not standalone Python.
# Source ward data and population raster are read-only. Output is a new GeoPackage.
from pathlib import Path
import math
from collections import Counter
import numpy as np
from osgeo import gdal, ogr, osr
from qgis.core import (
    QgsProject, QgsVectorLayer, QgsRasterLayer, QgsGeometry, QgsRectangle,
    QgsCoordinateTransform, QgsField, QgsFields, QgsFeature, QgsWkbTypes,
    QgsMemoryProviderUtils, QgsVectorFileWriter, QgsFillSymbol,
    QgsRendererCategory, QgsCategorizedSymbolRenderer, QgsPalLayerSettings,
    QgsVectorLayerSimpleLabeling, QgsTextFormat, QgsTextBufferSettings,
)
from qgis.PyQt.QtCore import QMetaType
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QFileDialog


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run_population_exposure():
    project = QgsProject.instance()
    base_name = 'Mumbai_Ward_Heat_Flood_2025'
    source = iface.activeLayer()
    def suitable(layer):
        return (isinstance(layer, QgsVectorLayer) and layer.isValid()
                and Path(layer.source().split('|')[0]).stem == base_name)
    if not suitable(source):
        matches = [l for l in project.mapLayers().values() if suitable(l)]
        require(len(matches) == 1, 'Select Mumbai_Ward_Heat_Flood_2025 in Layers and run again.')
        source = matches[0]
    require(not source.isEditable(), 'Save or cancel current edits in the source layer first.')
    require(source.featureCount() == 24, 'Expected exactly 24 wards in source layer.')
    required = {'Name', 'QLST_mean', 'Heat_Rank', 'Heat_Class', 'FSI_mean', 'Flood_Rank'}
    require(required.issubset(source.fields().names()),
            'Source does not contain all expected heat and flood indicators.')
    feats = list(source.getFeatures())
    names = [str(f['Name']).strip() for f in feats]
    require(len(set(names)) == 24 and all(names), 'Ward names are missing or duplicated.')
    source_path = Path(source.source().split('|')[0])
    filename = 'Mumbai_Population_2025.tif'
    candidates = [source_path.parent / "rasters" / filename,
                  source_path.parent / filename,
                  source_path.parent / 'Final Project' / filename,
                  Path.home() / 'Downloads' / filename]
    if '__file__' in globals():
        candidates.insert(0, Path(__file__).resolve().parent / filename)
    raster_path = next((p for p in candidates if p.is_file()), None)
    if raster_path is None:
        selected, _ = QFileDialog.getOpenFileName(
            None, 'Select Mumbai_Population_2025.tif', str(source_path.parent),
            'GeoTIFF (*.tif *.tiff)')
        require(bool(selected), 'Population raster selection cancelled. No data were changed.')
        raster_path = Path(selected)
    require(raster_path.stem.startswith('Mumbai_Population_2025'),
            'Please select the exported Mumbai_Population_2025 GeoTIFF.')
    ds = gdal.Open(str(raster_path), gdal.GA_ReadOnly)
    require(ds is not None and ds.RasterCount == 1, 'Expected a readable one-band population raster.')
    gt = ds.GetGeoTransform()
    require(all(math.isclose(a, b, abs_tol=1e-6) for a,b in
                zip([gt[1],gt[2],gt[4],gt[5]],[100,0,0,-100])),
            'Population raster is not a north-up 100 x 100 m grid. Check the GEE export.')
    require(abs((gt[0] + 18041000)/100 - round((gt[0] + 18041000)/100)) < 1e-6
            and abs((gt[3] - 9000000)/100 - round((gt[3] - 9000000)/100)) < 1e-6,
            'Population grid is not aligned with the native GHSL transform.')
    srs = ds.GetSpatialRef()
    require(srs is not None, 'Raster CRS is missing.')
    expected = osr.SpatialReference()
    expected.SetFromUserInput('ESRI:54009')
    for crs in (srs, expected):
        crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    # WKT naming may differ; verify actual projection and datum/units if needed.
    same = bool(srs.IsSame(expected))
    if not same:
        same = (str(srs.GetAttrValue('PROJECTION')).lower() == 'mollweide'
                and bool(srs.IsSameGeogCS(expected))
                and abs(srs.GetLinearUnits()-1) < 1e-9
                and all(abs(srs.GetProjParm(p, 0) - expected.GetProjParm(p, 0)) < 1e-8
                        for p in ('central_meridian','false_easting','false_northing')))
    require(same, 'Raster is not the expected World Mollweide projection; do not resample population.')
    raster_layer = QgsRasterLayer(str(raster_path), 'Mumbai_Population_2025')
    require(raster_layer.isValid() and raster_layer.crs().isValid(), 'QGIS cannot read the raster CRS.')
    transform = QgsCoordinateTransform(source.crs(), raster_layer.crs(), project)
    band = ds.GetRasterBand(1)
    nodata = band.GetNoDataValue()
    print(f'Population grid checked: 100 m, World Mollweide, NoData={nodata}.')
    print('Calculating area-weighted population on native cells; no raster resampling.')
    x0, y0 = gt[0], gt[3]
    width, height = ds.RasterXSize, ds.RasterYSize
    raster_wkt = ds.GetProjectionRef()
    results = []
    projected = []
    for f, name in zip(feats, names):
        geom = QgsGeometry(f.geometry())
        require(not geom.isEmpty() and geom.isGeosValid(), f'Invalid geometry for ward {name}.')
        geom.transform(transform)
        require(not geom.isEmpty() and geom.isGeosValid(), f'Invalid transformed geometry for {name}.')
        area = geom.area()
        require(math.isfinite(area) and area > 0, f'Invalid ward area: {name}.')
        projected.append(geom)
        bbox = geom.boundingBox()
        c0 = max(0, math.floor((bbox.xMinimum()-x0)/100)-1)
        c1 = min(width, math.ceil((bbox.xMaximum()-x0)/100)+1)
        r0 = max(0, math.floor((y0-bbox.yMaximum())/100)-1)
        r1 = min(height, math.ceil((y0-bbox.yMinimum())/100)+1)
        nx, ny = c1-c0, r1-r0
        require(nx > 0 and ny > 0, f'Ward {name} is outside the population raster.')
        # Identify candidate native pixels with ALL_TOUCHED. Exact polygon-cell
        # intersection area is used for partial cells; full cells use weight 1.
        mem_r = gdal.GetDriverByName('MEM').Create('', nx, ny, 1, gdal.GDT_Byte)
        mem_r.SetGeoTransform((x0+c0*100,100,0,y0-r0*100,0,-100))
        mem_r.SetProjection(raster_wkt)
        mem_r.GetRasterBand(1).Fill(0)
        mem_v = ogr.GetDriverByName('Memory').CreateDataSource('')
        vl = mem_v.CreateLayer('ward', srs=srs, geom_type=ogr.wkbUnknown)
        of = ogr.Feature(vl.GetLayerDefn())
        og = ogr.CreateGeometryFromWkb(bytes(geom.asWkb()))
        require(og is not None, f'Cannot convert ward {name} geometry.')
        of.SetGeometry(og)
        require(vl.CreateFeature(of) == 0, f'Cannot rasterize ward {name}.')
        require(gdal.RasterizeLayer(mem_r,[1],vl,burn_values=[1],options=['ALL_TOUCHED=TRUE']) == 0,
                f'Rasterization failed for {name}.')
        candidates_mask = mem_r.ReadAsArray().astype(bool)
        values = band.ReadAsArray(c0,r0,nx,ny).astype(np.float64)
        valid = np.isfinite(values) & (values >= 0)
        if nodata is not None and math.isfinite(nodata):
            valid &= values != nodata
        valid &= band.GetMaskBand().ReadAsArray(c0,r0,nx,ny) != 0
        engine = QgsGeometry.createGeometryEngine(geom.constGet())
        engine.prepareGeometry()
        pop, covered = 0.0, 0.0
        for rr, cc in np.argwhere(candidates_mask & valid):
            xmin = x0 + (c0 + int(cc))*100
            ymax = y0 - (r0 + int(rr))*100
            cell = QgsGeometry.fromRect(QgsRectangle(xmin,ymax-100,xmin+100,ymax))
            if engine.contains(cell.constGet()):
                overlap = 10000.0
            else:
                inter = geom.intersection(cell)
                require(not inter.lastError(), f'Intersection error for {name}: {inter.lastError()}')
                overlap = min(10000.0,max(0.0,inter.area()))
            covered += overlap
            pop += float(values[rr,cc]) * overlap/10000.0
        require(covered > 0, f'No valid population cells overlap ward {name}.')
        coverage = 100*covered/area
        require(coverage <= 100.01, f'Unexpected area coverage >100% for {name}: {coverage:.3f}.')
        area_km2 = area/1e6
        results.append({'feature': f, 'name':name, 'pop':pop, 'area':area_km2,
                        'coverage':min(100.0,coverage), 'density':pop/area_km2})
        print(f'{name:4} | estimated population {pop:12,.1f} | coverage {coverage:6.2f}%')
    union = QgsGeometry.unaryUnion(projected)
    require(not union.isEmpty() and not union.lastError(), 'Could not check overlap of ward geometries.')
    summed_area = sum(r['area'] for r in results)*1e6
    overlap_pct = max(0.0,100*(summed_area-union.area())/summed_area)
    total = sum(r['pop'] for r in results)
    require(total > 0 and math.isfinite(total), 'Total ward population is invalid.')
    require(total <= 19067491.47*1.01, 'Ward population unexpectedly exceeds the GEE study-region total. Check boundaries and raster.')
    low = min(r['density'] for r in results)
    high = max(r['density'] for r in results)
    require(high > low, 'Population density does not vary; cannot create relative exposure ranks.')
    ordered = sorted(results,key=lambda r:(-r['density'],r['name']))
    for rank,r in enumerate(ordered,1):
        r['rank'] = rank
        r['class'] = ('Very High' if rank<=6 else 'High' if rank<=12 else 'Moderate' if rank<=18 else 'Low')
        r['score'] = (r['density']-low)/(high-low)
    fields = QgsFields(source.fields())
    T = QMetaType.Type
    new_fields = [('Pop_2025',T.Double),('Pop_Area_km2',T.Double),('Pop_Density',T.Double),
                  ('Pop_Share_pct',T.Double),('Pop_Cover_pct',T.Double),
                  ('Exposure_Score',T.Double),('Exposure_Rank',T.Int),('Exposure_Class',T.QString)]
    for name, kind in new_fields:
        require(name not in fields.names(), f'Field already exists in source: {name}.')
        require(fields.append(QgsField(name,kind)), f'Cannot create field {name}.')
    output_name = 'Mumbai_Ward_Heat_Flood_Population_2025'
    mem = QgsMemoryProviderUtils.createMemoryLayer(output_name,fields,source.wkbType(),source.crs())
    require(mem is not None and mem.isValid(), 'Could not create output memory layer.')
    out_feats=[]
    for r in results:
        f = r['feature']
        out = QgsFeature(fields)
        out.setGeometry(f.geometry())
        out.setAttributes(f.attributes()+[r['pop'],r['area'],r['density'],100*r['pop']/total,
                            r['coverage'],r['score'],r['rank'],r['class']])
        out_feats.append(out)
    ok, _ = mem.dataProvider().addFeatures(out_feats)
    require(ok and mem.featureCount()==24,'Could not populate the new ward layer.')
    mem.updateExtents()
    out_path=source_path.parent/(output_name+'.gpkg')
    suffix=2
    while out_path.exists():
        out_path=source_path.parent/(f'{output_name}_v{suffix}.gpkg')
        suffix+=1
    opts=QgsVectorFileWriter.SaveVectorOptions()
    opts.driverName='GPKG'
    opts.layerName=output_name
    # Avoid duplicate/invalid source FIDs being used by the GeoPackage writer;
    # the existing source fid values are unique (verified on the input layer).
    res=QgsVectorFileWriter.writeAsVectorFormatV3(mem,str(out_path),project.transformContext(),opts)
    require(res[0]==QgsVectorFileWriter.WriterError.NoError, f'GeoPackage export failed: {res}')
    output=QgsVectorLayer(str(out_path)+'|layername='+output_name,output_name,'ogr')
    require(output.isValid() and output.featureCount()==24,'Saved GeoPackage could not be verified.')
    saved=list(output.getFeatures())
    require(set(output.fields().names()).issuperset(source.fields().names()),'Existing attribute fields not preserved.')
    require(sorted(int(f['Exposure_Rank']) for f in saved)==list(range(1,25)), 'Saved exposure ranks invalid.')
    require(math.isclose(sum(float(f['Pop_2025']) for f in saved),total,rel_tol=1e-9), 'Saved population totals mismatch.')
    require(math.isclose(sum(float(f['Pop_Share_pct']) for f in saved),100,abs_tol=1e-7),'Population shares do not sum to 100%.')
    print('\nPHASE 11.3 COMPLETED — 24 wards saved and verified.')
    print(f'Output: {out_path}')
    print(f'Total estimated ward population: {total:,.2f}')
    print(f'Estimated population raster coverage: {min(r["coverage"] for r in results):.2f}–{max(r["coverage"] for r in results):.2f}%')
    print('Wards with coverage below 95%:',[r['name'] for r in results if r['coverage']<95])
    print(f'Estimated ward polygon overlap: {overlap_pct:.5f}% of summed area')
    if overlap_pct>0.1:
        print('WARNING: ward overlap may cause double-counting; review before reporting total.')
    print('Exposure class counts:',dict(Counter(r['class'] for r in results)))
    print('Five highest population-density wards:')
    for r in ordered[:5]:
        print(f'{r["rank"]}. {r["name"]} | {r["density"]:,.1f} people/km2 | pop {r["pop"]:,.1f} | score {r["score"]:.4f}')
    print('Five largest population estimates:')
    for r in sorted(results,key=lambda r:-r['pop'])[:5]:
        print(f'{r["name"]} | {r["pop"]:,.1f} people')
    print('Exposure score is relative population density, not a measured number of people exposed to hazards.')
    # Visualisation is separate from the successful data export.
    project.addMapLayer(output)
    iface.setActiveLayer(output)
    try:
        cats=[]
        for name,color in [('Very High','#54278F'),('High','#756BB1'),('Moderate','#9E9AC8'),('Low','#EFEDF5')]:
            symbol=QgsFillSymbol.createSimple({'color':color,'outline_color':'#424242','outline_width':'0.20'})
            cats.append(QgsRendererCategory(name,symbol,name))
        output.setRenderer(QgsCategorizedSymbolRenderer('Exposure_Class',cats))
        labels=QgsPalLayerSettings()
        labels.fieldName='trim("Name")'
        labels.isExpression=True
        fmt=QgsTextFormat(); fmt.setSize(9); fmt.setColor(QColor('#222222'))
        buf=QgsTextBufferSettings(); buf.setEnabled(True); buf.setSize(0.8); buf.setColor(QColor('white'))
        fmt.setBuffer(buf); labels.setFormat(fmt)
        output.setLabeling(QgsVectorLayerSimpleLabeling(labels)); output.setLabelsEnabled(True)
        output.triggerRepaint()
        root=project.layerTreeRoot()
        for node in root.findLayers():
            node.setItemVisibilityChecked(node.layerId()==output.id())
        iface.zoomToActiveLayer()
        print('Population exposure map styled. Save the QGIS project with Ctrl+S.')
    except Exception as exc:
        print('Population data are saved; optional map styling needs review:',exc)


run_population_exposure()

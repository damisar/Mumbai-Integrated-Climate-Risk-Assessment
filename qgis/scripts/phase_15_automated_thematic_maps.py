"""QGIS 4.2: duplicate the integrated-risk layout and export three thematic maps.
Run inside the QGIS Python console, with the Mumbai project open.
Does not change analytical attributes or overwrite existing layouts/exports.
"""
from pathlib import Path
import re
from qgis.core import (
    Qgis, QgsProject, QgsVectorLayer, QgsCategorizedSymbolRenderer,
    QgsLayoutItemMap, QgsLayoutItemLabel, QgsLayoutItemLegend,
    QgsMapLayerStyle, QgsLegendRenderer, QgsMapLayerLegendUtils,
    QgsLayoutExporter, QgsVectorLayerSimpleLabeling, QgsPalLayerSettings,
    QgsTextFormat, QgsTextBufferSettings
)
from qgis.PyQt.QtWidgets import QFileDialog
from qgis.PyQt.QtGui import QFont, QColor

ORDER = ['Very High', 'High', 'Moderate', 'Low']
SPECS = [
    ('Mumbai_Ward_Heat_Flood_2025', 'Flood Susceptibility - Mumbai',
     'Flood Susceptibility in Mumbai', 'Ward-Level Terrain-Based Flood Susceptibility',
     'Relative Flood Susceptibility', 'Mumbai_Flood_Susceptibility',
     'Data: Elevation and slope; Mumbai administrative ward boundaries.\n'
     'Method: Terrain-based susceptibility index; four relative ward classes (six wards each).\n'
     'Historical flood evidence is complementary. Scores are not annual flood probabilities.'),
    ('Mumbai_Ward_Heat_Flood_Population_2025', 'Population Exposure - Mumbai 2025',
     'Population Exposure in Mumbai', 'Ward-Level Population Density Assessment - 2025',
     'Relative Exposure', 'Mumbai_Population_Exposure_2025',
     'Data: 2025 gridded population estimates and Mumbai administrative ward boundaries.\n'
     'Method: Relative population density; four relative ward classes (six wards each).\n'
     'Scores are an exposure proxy, not measured numbers of people affected by hazards.'),
    ('Mumbai_Ward_Heat_Flood_Population_Vulnerability', 'Social Vulnerability - Mumbai 2011',
     'Social Vulnerability in Mumbai', 'Ward-Level Historical Vulnerability Proxy - 2011',
     'Relative Vulnerability', 'Mumbai_Social_Vulnerability_2011',
     'Data: 2011 census indicators and settlement data; Mumbai administrative ward boundaries.\n'
     'Method: Child population, non-literacy and settlement indicators; four relative ward classes.\n'
     'Historical proxy, not a measurement of current vulnerability.'),
]

def norm(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())

def get_layer(project, key):
    target = norm(key)
    matches = [l for l in project.mapLayers().values()
               if isinstance(l, QgsVectorLayer) and l.isValid() and
               (norm(l.name()) == target or
                norm(Path(l.source().split('|')[0]).stem) == target)]
    if len(matches) != 1:
        raise RuntimeError(f'Expected one layer for {key}; found {len(matches)}. Check the Layers panel.')
    return matches[0]

def one(items, cls, predicate=lambda x: True):
    found = [i for i in items if isinstance(i, cls) and predicate(i)]
    if len(found) != 1:
        raise RuntimeError(f'Expected one {cls.__name__}; found {len(found)}.')
    return found[0]

def layout_parts(layout):
    items = layout.items()
    return (one(items, QgsLayoutItemMap), one(items, QgsLayoutItemLegend),
            one(items, QgsLayoutItemLabel, lambda i: 'integrated climate risk in mumbai' in i.text().lower()),
            one(items, QgsLayoutItemLabel, lambda i: 'ward-level assessment' in i.text().lower()),
            one(items, QgsLayoutItemLabel, lambda i: 'data sources:' in i.text().lower()))

def category_order(layer):
    r = layer.renderer()
    if not isinstance(r, QgsCategorizedSymbolRenderer):
        raise RuntimeError(f'{layer.name()}: expected the existing categorized renderer.')
    cats = r.categories()
    labels = [str(c.label()).strip() for c in cats]
    if any(labels.count(k) != 1 for k in ORDER):
        raise RuntimeError(f'{layer.name()}: expected four unique severity labels, found {labels}.')
    if any(not cats[labels.index(k)].renderState() for k in ORDER):
        raise RuntimeError(f'{layer.name()}: a required category is switched off.')
    field = r.classAttribute()
    if field not in layer.fields().names():
        raise RuntimeError(f'{layer.name()}: classification field not found: {field}.')
    counts = {k: 0 for k in ORDER}
    for f in layer.getFeatures():
        v = str(f[field]).strip()
        if v not in counts:
            raise RuntimeError(f'{layer.name()}: unexpected class {v!r}.')
        counts[v] += 1
    if any(n != 6 for n in counts.values()):
        raise RuntimeError(f'{layer.name()}: expected six wards per class; found {counts}.')
    return [labels.index(k) for k in ORDER]

def style_for(layer):
    # Use a temporary clone so the underlying project layer is not restyled.
    clone = layer.clone()
    if not clone.labelsEnabled():
        if 'Name' not in clone.fields().names():
            raise RuntimeError(f'{layer.name()}: missing Name field.')
        pal = QgsPalLayerSettings()
        pal.fieldName = 'trim("Name")'
        pal.isExpression = True
        fmt = QgsTextFormat()
        fmt.setFont(QFont('Arial', 10, QFont.Weight.Bold))
        fmt.setSize(10)
        fmt.setColor(QColor('#222222'))
        buf = QgsTextBufferSettings()
        buf.setEnabled(True)
        buf.setSize(1)
        buf.setColor(QColor('white'))
        fmt.setBuffer(buf)
        pal.setFormat(fmt)
        clone.setLabeling(QgsVectorLayerSimpleLabeling(pal))
        clone.setLabelsEnabled(True)
    style = QgsMapLayerStyle()
    style.readFromLayer(clone)
    return style.xmlData()

def run():
    project = QgsProject.instance()
    manager = project.layoutManager()
    templates = [l for l in manager.printLayouts()
                 if norm(l.name()) == norm('Integrated Climate Risk - Mumbai')]
    if len(templates) != 1:
        raise RuntimeError('Cannot uniquely find the Integrated Climate Risk - Mumbai layout.')
    template = templates[0]
    layout_parts(template)
    if not project.fileName():
        raise RuntimeError('Save your QGIS project first.')
    default = Path(project.fileName()).parent / 'Final Project' / 'Final_Maps'
    start = str(default if default.is_dir() else Path(project.fileName()).parent)
    out = QFileDialog.getExistingDirectory(None, 'Select your existing Final_Maps folder', start)
    if not out:
        print('Cancelled. No changes made.')
        return
    folder = Path(out)
    prepared = []
    for spec in SPECS:
        key, name, title, sub, legend_title, stem, note = spec
        layer = get_layer(project, key)
        if layer.featureCount() != 24:
            raise RuntimeError(f'{key}: expected 24 wards.')
        order = category_order(layer)
        if manager.layoutByName(name) or any((folder / (stem + ext)).exists() for ext in ('.png', '.pdf')):
            raise RuntimeError(f'{name}: layout or output already exists. Nothing overwritten; use a different output/layout name or inspect existing results.')
        prepared.append((spec, layer, order, style_for(layer)))
    for spec, layer, order, style_xml in prepared:
        _, name, title, sub, legend_title, stem, note = spec
        layout = manager.duplicateLayout(template, name)
        if layout is None:
            raise RuntimeError(f'Layout duplication failed: {name}')
        try:
            map_item, legend, title_item, sub_item, footer = layout_parts(layout)
            map_item.setFollowVisibilityPreset(False)
            map_item.setLayers([layer])
            map_item.setKeepLayerSet(True)
            map_item.setLayerStyleOverrides({layer.id(): style_xml})
            map_item.setKeepLayerStyles(True)
            map_item.refresh()
            title_item.setText(title)
            sub_item.setText(sub)
            footer.setText(note + '\nTools: Google Earth Engine and QGIS | CRS: EPSG:32643.')
            legend.setLinkedMap(map_item)
            legend.setTitle(legend_title)
            legend.setSyncMode(Qgis.LegendSyncMode.Manual)
            model = legend.model()
            root = model.rootGroup()
            root.removeAllChildren()
            node = root.addLayer(layer)
            QgsLegendRenderer.setNodeLegendStyle(node, Qgis.LegendComponent.Hidden)
            QgsMapLayerLegendUtils.setLegendNodeOrder(node, order)
            model.refreshLayerLegend(node)
            legend.adjustBoxSize()
            legend.refresh()
            layout.renderContext().setDpi(300)
            layout.refresh()
            exporter = QgsLayoutExporter(layout)
            image = QgsLayoutExporter.ImageExportSettings()
            image.dpi = 300
            pdf = QgsLayoutExporter.PdfExportSettings()
            pdf.dpi = 300
            png_path = folder / (stem + '.png')
            pdf_path = folder / (stem + '.pdf')
            if exporter.exportToImage(str(png_path), image) != QgsLayoutExporter.Success:
                raise RuntimeError(f'PNG export failed: {png_path}')
            if exporter.exportToPdf(str(pdf_path), pdf) != QgsLayoutExporter.Success:
                raise RuntimeError(f'PDF export failed: {pdf_path}')
            print(f'CREATED: {name} | 24 wards | {png_path.name} | {pdf_path.name}')
        except Exception:
            print(f'Check incomplete layout {name} and any partial exports before retrying.')
            raise
    print(f'PHASE 15: THREE MAPS EXPORTED to {folder}')
    print('Inspect the PNGs and PDFs for label placement, complete footer and matching legend. Then save project with Ctrl+S.')

run()

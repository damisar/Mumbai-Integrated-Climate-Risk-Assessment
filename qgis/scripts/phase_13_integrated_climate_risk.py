# Phase 13: relative, additive multi-hazard screening index, not absolute risk.
# Run as a complete script in QGIS 4.x. Does not edit existing data.
from pathlib import Path
from math import isfinite, isclose
from collections import Counter
from qgis.core import (QgsProject, QgsVectorLayer, QgsFields, QgsField,
    QgsFeature, QgsMemoryProviderUtils, QgsVectorFileWriter, QgsFillSymbol,
    QgsRendererCategory, QgsCategorizedSymbolRenderer, QgsPalLayerSettings,
    QgsTextFormat, QgsTextBufferSettings, QgsVectorLayerSimpleLabeling,
    QgsVariantUtils)
from qgis.PyQt.QtCore import QMetaType
from qgis.PyQt.QtGui import QColor
from qgis.utils import iface
import csv


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def normalize(values):
    lo, hi = min(values), max(values)
    require(hi > lo, 'Cannot normalize a constant indicator.')
    return [(v-lo)/(hi-lo) for v in values]


def calculate(rows):
    # Inputs: heat = quality-filtered mean LST; flood = mean terrain FSI;
    # exposure = previously normalized density; vulnerability = 2011 proxy.
    for r, h, f in zip(rows, normalize([r['temp'] for r in rows]),
                      normalize([r['fsi'] for r in rows])):
        e, v, alt = r['exposure'], r['vuln'], r['alt']
        r.update(heat=h, flood=f, hazard=(h+f)/2,
                 heat_risk=(h+e+v)/3, flood_risk=(f+e+v)/3,
                 risk=((h+f)/2+e+v)/3,
                 alt_risk=((h+f)/2+e+alt)/3,
                 heat70=(0.7*h+0.3*f+e+v)/3,
                 flood70=(0.3*h+0.7*f+e+v)/3,
                 hazard50=0.5*((h+f)/2)+0.25*e+0.25*v)
    scenarios={'risk':'rank','alt_risk':'alt_rank','heat70':'heat70_rank',
               'flood70':'flood70_rank','hazard50':'hazard50_rank'}
    for score,rank in scenarios.items():
        for i,r in enumerate(sorted(rows,key=lambda r:(-r[score],r['name'])),1):
            require(0<=r[score]<=1,'Invalid index: '+r['name'])
            r[rank]=i
    for r in rows:
        i=r['rank']; r['class']='Very High' if i<=6 else 'High' if i<=12 else 'Moderate' if i<=18 else 'Low'
        ranks=[r[k] for k in scenarios.values()]
        r['rank_min'],r['rank_max']=min(ranks),max(ranks)
        r['top6_n']=sum(i<=6 for i in ranks)
    return sorted(rows,key=lambda r:r['rank'])


def run():
    project=QgsProject.instance()
    prefix='Mumbai_Ward_Heat_Flood_Population_Vulnerability'
    def suitable(l):
        return isinstance(l,QgsVectorLayer) and l.isValid() and Path(l.source().split('|')[0]).stem.startswith(prefix)
    source=iface.activeLayer()
    if not suitable(source):
        matches=[l for l in project.mapLayers().values() if suitable(l)]
        require(len(matches)==1,'Select the Phase 12 vulnerability layer and rerun.')
        source=matches[0]
    require(not source.isEditable(),'Save or cancel existing edits first.')
    inputs={'temp':'QLST_mean','fsi':'FSI_mean','exposure':'Exposure_Score',
            'vuln':'Vulnerability_Score','alt':'Vuln_Alt_Score','pop':'Pop_2025'}
    require(set(inputs.values()).union({'Name','Census_Year'}).issubset(source.fields().names()),'Expected Phase 12 fields missing.')
    features=list(source.getFeatures())
    names=[str(f['Name']).strip() for f in features]
    expected={'A','B','C','D','E','F/S','F/N','G/S','G/N','H/E','H/W','K/E','K/W','P/S','P/N','R/S','R/C','R/N','L','M/E','M/W','N','S','T'}
    require(len(names)==24 and set(names)==expected,'Expected exactly 24 unique ward codes.')
    rows=[]
    for f,n in zip(features,names):
        r={'name':n}
        require(not QgsVariantUtils.isNull(f['Census_Year']) and int(f['Census_Year'])==2011,'Unexpected census year: '+n)
        for k,field in inputs.items():
            require(not QgsVariantUtils.isNull(f[field]),'Missing '+field+' for '+n)
            r[k]=float(f[field]); require(isfinite(r[k]),'Nonfinite '+field+' for '+n)
        require(all(0<=r[k]<=1 for k in ['fsi','exposure','vuln','alt']) and r['pop']>=0,'Invalid input for '+n)
        require(f.hasGeometry() and not f.geometry().isEmpty(),'Missing ward geometry: '+n)
        rows.append(r)
    ordered=calculate(rows); by_name={r['name']:r for r in rows}
    T=QMetaType.Type
    new=[('Heat_Score','heat',T.Double),('Flood_Score','flood',T.Double),('Hazard_Score','hazard',T.Double),
         ('Heat_Risk_Score','heat_risk',T.Double),('Flood_Risk_Score','flood_risk',T.Double),
         ('Risk_Score','risk',T.Double),('Risk_Rank','rank',T.Int),('Risk_Class','class',T.QString),
         ('Risk_Alt_Score','alt_risk',T.Double),('Risk_Alt_Rank','alt_rank',T.Int),
         ('Risk_Heat70','heat70',T.Double),('Rank_Heat70','heat70_rank',T.Int),
         ('Risk_Flood70','flood70',T.Double),('Rank_Flood70','flood70_rank',T.Int),
         ('Risk_Hazard50','hazard50',T.Double),('Rank_Hazard50','hazard50_rank',T.Int),
         ('Risk_Rank_Min','rank_min',T.Int),('Risk_Rank_Max','rank_max',T.Int),('Risk_Top6_N','top6_n',T.Int)]
    fields=QgsFields(source.fields())
    for name,key,kind in new:
        require(name not in fields.names(),'Existing field: '+name)
        require(fields.append(QgsField(name,kind)),'Could not add '+name)
    out_name='Mumbai_Ward_Integrated_Climate_Risk'
    mem=QgsMemoryProviderUtils.createMemoryLayer(out_name,fields,source.wkbType(),source.crs())
    require(mem is not None and mem.isValid(),'Could not create output layer.')
    records=[]
    for f,n in zip(features,names):
        g=QgsFeature(fields); g.setGeometry(f.geometry()); g.setAttributes(f.attributes()+[by_name[n][k] for _,k,_ in new]); records.append(g)
    ok,_=mem.dataProvider().addFeatures(records)
    require(ok and mem.featureCount()==24,'Could not create all 24 output features.')
    mem.updateExtents()
    parent=Path(source.source().split('|')[0]).parent
    path=parent/(out_name+'.gpkg'); i=2
    while path.exists() or path.with_suffix('.csv').exists():
        path=parent/(out_name+'_v'+str(i)+'.gpkg'); i+=1
    opts=QgsVectorFileWriter.SaveVectorOptions(); opts.driverName='GPKG'; opts.layerName=out_name
    res=QgsVectorFileWriter.writeAsVectorFormatV3(mem,str(path),project.transformContext(),opts)
    require(res[0]==QgsVectorFileWriter.WriterError.NoError,'GeoPackage export failed: '+str(res))
    saved=QgsVectorLayer(str(path)+'|layername='+out_name,out_name,'ogr')
    require(saved.isValid() and saved.featureCount()==24,'Output verification failed.')
    require(set(source.fields().names()).issubset(saved.fields().names()),'Input fields not preserved.')
    check=list(saved.getFeatures())
    require(sorted(int(f['Risk_Rank']) for f in check)==list(range(1,25)),'Saved ranks invalid.')
    require(all(isclose(float(f['Risk_Score']),by_name[str(f['Name']).strip()]['risk'],abs_tol=1e-10) for f in check),'Saved score mismatch.')
    project.addMapLayer(saved); iface.setActiveLayer(saved)
    print('\nPHASE 13 COMPLETED — 24 wards saved and verified.')
    print('Output:',path)
    print('Ward | Heat | Flood | Exposure | Vulnerability | Risk | Rank | Rank range | Top-six scenarios')
    for r in ordered:
        print(f'{r["name"]:4} | {r["heat"]:.4f} | {r["flood"]:.4f} | {r["exposure"]:.4f} | {r["vuln"]:.4f} | {r["risk"]:.4f} | {r["rank"]:2} | {r["rank_min"]:2}-{r["rank_max"]:2} | {r["top6_n"]}/5')
    top={r['name'] for r in ordered[:6]}
    print('Class counts:',dict(Counter(r['class'] for r in rows)))
    for label,key in [('Alternative settlement data','alt_rank'),('70% heat hazard','heat70_rank'),('70% flood hazard','flood70_rank'),('50% combined hazard dimension','hazard50_rank')]:
        print(label+': top-six overlap',len(top & {r['name'] for r in rows if r[key]<=6}),'/6; max rank shift',max(abs(r['rank']-r[key]) for r in rows))
    print('Top six in all five scenarios:',[r['name'] for r in ordered if r['top6_n']==5])
    print('Relative screening only; not flood probability, measured exposure or expected losses. Vulnerability proxy: 2011.')
    try:
        csvpath=path.with_suffix('.csv')
        columns=['Ward']+list(inputs.values())+[n for n,_,_ in new]
        with csvpath.open('x',newline='',encoding='utf-8-sig') as file:
            writer=csv.writer(file); writer.writerow(columns)
            for r in ordered:
                writer.writerow([r['name']]+[r[k] for k in inputs]+[r[k] for _,k,_ in new])
        print('Ranked results CSV:',csvpath)
    except Exception as exc:
        print('GeoPackage saved; optional CSV export failed:',exc)
    try:
        cats=[]
        for name,color in [('Very High','#7F0000'),('High','#D7301F'),('Moderate','#FC8D59'),('Low','#FEE8C8')]:
            symbol=QgsFillSymbol.createSimple({'color':color,'outline_color':'#424242','outline_width':'0.20'})
            cats.append(QgsRendererCategory(name,symbol,name))
        saved.setRenderer(QgsCategorizedSymbolRenderer('Risk_Class',cats))
        labels=QgsPalLayerSettings(); labels.fieldName='trim("Name")'; labels.isExpression=True
        fmt=QgsTextFormat(); fmt.setSize(9); fmt.setColor(QColor('#222222'))
        buf=QgsTextBufferSettings(); buf.setEnabled(True); buf.setSize(0.8); buf.setColor(QColor('white')); fmt.setBuffer(buf); labels.setFormat(fmt)
        saved.setLabeling(QgsVectorLayerSimpleLabeling(labels)); saved.setLabelsEnabled(True); saved.triggerRepaint()
        for node in project.layerTreeRoot().findLayers(): node.setItemVisibilityChecked(node.layerId()==saved.id())
        iface.zoomToActiveLayer(); print('Map styled. Close console, zoom to layer and save project (Ctrl+S).')
    except Exception as exc:
        print('Data saved; optional styling needs review:',exc)

run()

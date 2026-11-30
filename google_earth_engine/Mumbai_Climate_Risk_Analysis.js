
/************************************************************
 PROJECT: Mumbai Urban Heat Island and Climate Risk Assessment
 PHASE 1: Study Area and Satellite Data Acquisition
************************************************************/

// 1. Define the preliminary Mumbai study area
var mumbai = ee.Geometry.Rectangle([
  72.77, 18.89, 73.00, 19.30
]);

// 2. Centre the map on Mumbai
Map.centerObject(mumbai, 11);
Map.setOptions('SATELLITE');

// 3. Display the study area boundary
Map.addLayer(mumbai, {color: 'yellow'}, 'Mumbai Study Area', false);

// 4. Import Landsat 8 satellite data
var landsat = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .filterBounds(mumbai)
  .filter(ee.Filter.eq('PROCESSING_LEVEL', 'L2SP'))
  .filter(ee.Filter.lt('CLOUD_COVER', 50));

// 5. Filter satellite images by year and season
var landsat2015 = landsat.filterDate('2015-03-01', '2015-06-01');

var landsat2020 = landsat.filterDate('2020-03-01', '2020-06-01');

var landsat2025 = landsat.filterDate('2025-03-01', '2025-06-01');

// 6. Check available satellite images
print('Mumbai Study Area:', mumbai);

print('Available images in 2015:', landsat2015.size());

print('Available images in 2020:', landsat2020.size());

print('Available images in 2025:', landsat2025.size());

print('Phase 1 completed');

/************************************************************
 PHASE 2: Cloud Masking and Data Preprocessing
************************************************************/

// 1. Define the preprocessing function
function preprocessLandsat(image) {

  var qa = image.select('QA_PIXEL');

  // Remove invalid pixels, clouds, shadows, snow and water
  var mask = qa.bitwiseAnd(1 << 0).eq(0)
    .and(qa.bitwiseAnd(1 << 1).eq(0))
    .and(qa.bitwiseAnd(1 << 2).eq(0))
    .and(qa.bitwiseAnd(1 << 3).eq(0))
    .and(qa.bitwiseAnd(1 << 4).eq(0))
    .and(qa.bitwiseAnd(1 << 5).eq(0))
    .and(qa.bitwiseAnd(1 << 7).eq(0));

  // Remove saturated pixels
  var saturationMask = image.select('QA_RADSAT').eq(0);

  // Scale surface reflectance bands
  var optical = image.select('SR_B.*')
    .multiply(0.0000275)
    .add(-0.2);

  // Convert surface temperature to degrees Celsius
  var thermal = image.select('ST_B10')
    .multiply(0.00341802)
    .add(149.0)
    .subtract(273.15)
    .rename('LST');

  return optical.addBands(thermal)
    .updateMask(mask)
    .updateMask(saturationMask)
    .copyProperties(image, ['system:time_start']);
}

// 2. Apply preprocessing to each collection
var clean2015 = landsat2015.map(preprocessLandsat);
var clean2020 = landsat2020.map(preprocessLandsat);
var clean2025 = landsat2025.map(preprocessLandsat);

// 3. Generate seasonal median composites
var composite2015 = clean2015.median().clip(mumbai);
var composite2020 = clean2020.median().clip(mumbai);
var composite2025 = clean2025.median().clip(mumbai);

// 4. Define natural-colour visualisation
var rgbVis = {
  bands: ['SR_B4', 'SR_B3', 'SR_B2'],
  min: 0,
  max: 0.3
};

// 5. Display preprocessed satellite images
Map.addLayer(composite2015, rgbVis, 'Mumbai RGB 2015', false);
Map.addLayer(composite2020, rgbVis, 'Mumbai RGB 2020', false);
Map.addLayer(composite2025, rgbVis, 'Mumbai RGB 2025', true);

// 6. Verify preprocessing
print('Preprocessed bands:', composite2025.bandNames());
print('Phase 2 completed');

/************************************************************
 PHASE 3: Land Surface Temperature (LST) Analysis
************************************************************/

// 1. Extract seasonal surface temperature
var lst2015 = composite2015.select('LST');
var lst2020 = composite2020.select('LST');
var lst2025 = composite2025.select('LST');

// 2. Define a consistent temperature colour scale
var lstVis = {
  min: 20,
  max: 50,
  palette: [
    '313695',
    '4575b4',
    '74add1',
    'abd9e9',
    'ffffbf',
    'fdae61',
    'f46d43',
    'd73027',
    'a50026'
  ]
};

// 3. Display historical temperature maps
Map.addLayer(lst2015, lstVis, 'LST 2015 (C)', false);
Map.addLayer(lst2020, lstVis, 'LST 2020 (C)', false);
Map.addLayer(lst2025, lstVis, 'LST 2025 (C)', true);

// 4. Check valid temperature observations
var count2015 = clean2015.select('LST').count().clip(mumbai);
var count2020 = clean2020.select('LST').count().clip(mumbai);
var count2025 = clean2025.select('LST').count().clip(mumbai);

var countVis = {
  min: 1,
  max: 12,
  palette: ['red', 'yellow', 'green']
};

Map.addLayer(count2015, countVis, 'Valid observations 2015', false);
Map.addLayer(count2020, countVis, 'Valid observations 2020', false);
Map.addLayer(count2025, countVis, 'Valid observations 2025', false);

print('Phase 3: LST layers created');

/************************************************************
 PHASE 4: Vegetation and Urbanisation Analysis
************************************************************/

// 1. Calculate indices for each satellite observation
function addIndices(image) {

  var ndvi = image.normalizedDifference(
    ['SR_B5', 'SR_B4']
  ).rename('NDVI');

  var ndbi = image.normalizedDifference(
    ['SR_B6', 'SR_B5']
  ).rename('NDBI');

  return image.addBands([ndvi, ndbi]);
}

// 2. Generate seasonal median index composites
var indices2015 = clean2015.map(addIndices)
  .select(['NDVI', 'NDBI']).median().clip(mumbai);

var indices2020 = clean2020.map(addIndices)
  .select(['NDVI', 'NDBI']).median().clip(mumbai);

var indices2025 = clean2025.map(addIndices)
  .select(['NDVI', 'NDBI']).median().clip(mumbai);

// 3. Extract vegetation indices
var ndvi2015 = indices2015.select('NDVI');
var ndvi2020 = indices2020.select('NDVI');
var ndvi2025 = indices2025.select('NDVI');

// 4. Extract built-up indices
var ndbi2015 = indices2015.select('NDBI');
var ndbi2020 = indices2020.select('NDBI');
var ndbi2025 = indices2025.select('NDBI');

// 5. Vegetation colour scale
var ndviVis = {
  min: 0,
  max: 0.8,
  palette: [
    '985b32', 'eee8ac', 'a6d96a',
    '1a9850', '006400'
  ]
};

// 6. Built-up colour scale
var ndbiVis = {
  min: -0.5,
  max: 0.5,
  palette: ['2166ac', 'ffffff', 'b2182b']
};

// 7. Display vegetation maps
Map.addLayer(ndvi2015, ndviVis, 'NDVI 2015', false);
Map.addLayer(ndvi2020, ndviVis, 'NDVI 2020', false);
Map.addLayer(ndvi2025, ndviVis, 'NDVI 2025', true);

// 8. Display built-up index maps
Map.addLayer(ndbi2015, ndbiVis, 'NDBI 2015', false);
Map.addLayer(ndbi2020, ndbiVis, 'NDBI 2020', false);
Map.addLayer(ndbi2025, ndbiVis, 'NDBI 2025', false);

print('Phase 4: NDVI and NDBI layers created');

/************************************************************
 PHASE 5: Historical Temperature Change Analysis (2015–2025)
************************************************************/

// 1. Identify comparable pixels across all three years
// Require at least 3 valid temperature observations per year

var commonMask = count2015.gte(3)
  .and(count2020.gte(3))
  .and(count2025.gte(3));

// 2. Apply the common observation mask

var comparable2015 = lst2015.updateMask(commonMask);
var comparable2020 = lst2020.updateMask(commonMask);
var comparable2025 = lst2025.updateMask(commonMask);

// 3. Calculate temperature changes

var change2015_2020 = comparable2020
  .subtract(comparable2015).rename('Change_2015_2020');

var change2020_2025 = comparable2025
  .subtract(comparable2020).rename('Change_2020_2025');

var change2015_2025 = comparable2025
  .subtract(comparable2015).rename('Change_2015_2025');

// 4. Define temperature change visualisation

var changeVis = {
  min: -5,
  max: 5,
  palette: [
    '2166ac',
    '67a9cf',
    'ffffff',
    'ef8a62',
    'b2182b'
  ]
};

// 5. Display temperature change maps

Map.addLayer(change2015_2020, changeVis,
  'LST Change 2015-2020', false);

Map.addLayer(change2020_2025, changeVis,
  'LST Change 2020-2025', false);

Map.addLayer(change2015_2025, changeVis,
  'LST Change 2015-2025', true);

// 6. Combine temperature statistics

var temperatureStack = comparable2015.rename('LST_2015')
  .addBands(comparable2020.rename('LST_2020'))
  .addBands(comparable2025.rename('LST_2025'))
  .addBands(change2015_2020)
  .addBands(change2020_2025)
  .addBands(change2015_2025);

// 7. Calculate mean temperature and changes

var temperatureStats = temperatureStack.reduceRegion({
  reducer: ee.Reducer.mean(),
  geometry: mumbai,
  scale: 100,
  crs: 'EPSG:32643',
  maxPixels: 1e9,
  tileScale: 4
});

print('Historical Temperature Statistics (C):',
  temperatureStats);

print('Phase 5: Historical temperature analysis created');

/************************************************************
 PHASE 5.6: Temperature Data Coverage Validation
************************************************************/

// 1. Identify areas observed at least once
var observedLand = count2015.unmask(0).gte(1)
  .or(count2020.unmask(0).gte(1))
  .or(count2025.unmask(0).gte(1));

// 2. Calculate area in square kilometres
var pixelAreaKm2 = ee.Image.pixelArea().divide(1e6);

var coverageStack = pixelAreaKm2
  .updateMask(observedLand)
  .rename('Observed_Area_km2')
  .addBands(
    pixelAreaKm2.updateMask(commonMask)
      .rename('Comparable_Area_km2')
  );

// 3. Calculate coverage statistics
var coverageStats = coverageStack.reduceRegion({
  reducer: ee.Reducer.sum(),
  geometry: mumbai,
  scale: 100,
  crs: 'EPSG:32643',
  maxPixels: 1e9,
  tileScale: 4
});

// 4. Calculate percentage coverage
var coveragePercent = ee.Number(
  coverageStats.get('Comparable_Area_km2')
).divide(
  ee.Number(coverageStats.get('Observed_Area_km2'))
).multiply(100);

// 5. Display results
print('Coverage statistics:', coverageStats);

print('Comparable coverage (%):', coveragePercent);

print('Phase 5: Coverage validation completed');

/************************************************************
 PHASE 6: Statistical Analysis of Urban Heat Factors
************************************************************/

// 1. Combine existing 2025 satellite indicators
var factorStack2025 = comparable2025
  .addBands(ndvi2025)
  .addBands(ndbi2025);

// 2. Generate reproducible random spatial samples
var samples2025 = factorStack2025.sample({
  region: mumbai,
  scale: 100,
  projection: ee.Projection('EPSG:32643'),
  numPixels: 3000,
  seed: 42,
  dropNulls: true,
  tileScale: 4,
  geometries: false
});

print('Valid sample size:', samples2025.size());

// 3. Pearson correlation: vegetation and temperature
var ndviCorrelation = samples2025.reduceColumns({
  reducer: ee.Reducer.pearsonsCorrelation(),
  selectors: ['NDVI', 'LST']
});

print('NDVI vs LST correlation:',
  ndviCorrelation.get('correlation'));

// 4. Pearson correlation: built-up index and temperature
var ndbiCorrelation = samples2025.reduceColumns({
  reducer: ee.Reducer.pearsonsCorrelation(),
  selectors: ['NDBI', 'LST']
});

print('NDBI vs LST correlation:',
  ndbiCorrelation.get('correlation'));

// 5. Check correlation between independent variables
var predictorCorrelation = samples2025.reduceColumns({
  reducer: ee.Reducer.pearsonsCorrelation(),
  selectors: ['NDVI', 'NDBI']
});

print('NDVI vs NDBI correlation:',
  predictorCorrelation.get('correlation'));

// 6. Add constant for multiple linear regression
var regressionSamples = samples2025.map(function(f) {
  return f.set('constant', 1);
});

// 7. Perform multiple linear regression
var regression = regressionSamples.reduceColumns({
  reducer: ee.Reducer.linearRegression(3, 1),
  selectors: ['constant', 'NDVI', 'NDBI', 'LST']
});

var coefficients = ee.Array(
  regression.get('coefficients')
);

print('Regression intercept:', coefficients.get([0, 0]));
print('NDVI coefficient:', coefficients.get([1, 0]));
print('NDBI coefficient:', coefficients.get([2, 0]));

print('Phase 6: Statistical factor analysis created');

/************************************************************
 PHASE 6.2: Regression Model Evaluation
************************************************************/

// 1. Extract existing regression coefficients
var b0 = ee.Number(coefficients.get([0, 0]));
var b1 = ee.Number(coefficients.get([1, 0]));
var b2 = ee.Number(coefficients.get([2, 0]));

// 2. Calculate mean observed temperature
var meanLST = ee.Number(
  regressionSamples.aggregate_mean('LST')
);

// 3. Calculate predicted temperatures and errors
var evaluatedSamples = regressionSamples.map(function(f) {

  var actual = ee.Number(f.get('LST'));

  var predicted = b0
    .add(b1.multiply(ee.Number(f.get('NDVI'))))
    .add(b2.multiply(ee.Number(f.get('NDBI'))));

  var error = actual.subtract(predicted);

  return f.set({
    'Predicted_LST': predicted,
    'Squared_Error': error.pow(2),
    'Absolute_Error': error.abs(),
    'Squared_Deviation': actual.subtract(meanLST).pow(2)
  });
});

// 4. Calculate R-squared
var sse = ee.Number(
  evaluatedSamples.aggregate_sum('Squared_Error')
);

var sst = ee.Number(
  evaluatedSamples.aggregate_sum('Squared_Deviation')
);

var rSquared = ee.Number(1).subtract(sse.divide(sst));

// 5. Calculate RMSE and MAE
var rmse = ee.Number(
  evaluatedSamples.aggregate_mean('Squared_Error')
).sqrt();

var mae = evaluatedSamples.aggregate_mean('Absolute_Error');

// 6. Calculate variance inflation factor
var predictorR = ee.Number(
  predictorCorrelation.get('correlation')
);

var vif = ee.Number(1).divide(
  ee.Number(1).subtract(predictorR.pow(2))
);

// 7. Display model evaluation results
print('Regression R-squared:', rSquared);
print('Regression RMSE (C):', rmse);
print('Regression MAE (C):', mae);
print('VIF for NDVI and NDBI:', vif);

print('Phase 6.2: Model evaluation completed');

/************************************************************
 PHASE 6.3: Statistical Visualisation
************************************************************/

// 1. Vegetation vs surface temperature
var ndviChart = ui.Chart.feature.byFeature(
  samples2025, 'NDVI', ['LST']
)
.setChartType('ScatterChart')
.setOptions({
  title: 'Vegetation vs Surface Temperature - Mumbai 2025',
  hAxis: {title: 'NDVI'},
  vAxis: {title: 'Land Surface Temperature (C)'},
  colors: ['2E7D32'],
  pointSize: 3,
  dataOpacity: 0.5,
  legend: {position: 'none'},
  trendlines: {
    0: {
      type: 'linear',
      color: 'black',
      lineWidth: 3,
      opacity: 0.8
    }
  }
});

print(ndviChart);

// 2. Built-up index vs surface temperature
var ndbiChart = ui.Chart.feature.byFeature(
  samples2025, 'NDBI', ['LST']
)
.setChartType('ScatterChart')
.setOptions({
  title: 'Built-up Index vs Surface Temperature - Mumbai 2025',
  hAxis: {title: 'NDBI'},
  vAxis: {title: 'Land Surface Temperature (C)'},
  colors: ['C2410C'],
  pointSize: 3,
  dataOpacity: 0.5,
  legend: {position: 'none'},
  trendlines: {
    0: {
      type: 'linear',
      color: 'black',
      lineWidth: 3,
      opacity: 0.8
    }
  }
});

print(ndbiChart);

// 3. Observed vs estimated temperature
var predictionChart = ui.Chart.feature.byFeature(
  evaluatedSamples, 'LST', ['Predicted_LST']
)
.setChartType('ScatterChart')
.setOptions({
  title: 'Observed vs Estimated Surface Temperature',
  hAxis: {title: 'Observed LST (C)'},
  vAxis: {title: 'Estimated LST (C)'},
  colors: ['1565C0'],
  pointSize: 3,
  dataOpacity: 0.5,
  legend: {position: 'none'}
});

print(predictionChart);

print('Phase 6.3: Statistical charts created');

/************************************************************
 PHASE 7: Surface Urban Heat Island Assessment
 Built-up vs Tree-covered Temperature Contrast
************************************************************/

// 1. Import ESA WorldCover land-cover data
var worldCover = ee.ImageCollection('ESA/WorldCover/v200')
  .first()
  .select('Map');

// 2. Calculate land-cover fractions at 100 m
function landCoverFraction(classValue) {

  return worldCover.eq(classValue)
    .reduceResolution({
      reducer: ee.Reducer.mean(),
      maxPixels: 1024
    })
    .reproject({
      crs: 'EPSG:32643',
      scale: 100
    })
    .clip(mumbai);
}

// ESA class 50 = Built-up
// ESA class 10 = Tree cover

var builtFraction = landCoverFraction(50);
var treeFraction = landCoverFraction(10);

// 3. Select predominantly homogeneous areas
var urbanMask = builtFraction.gte(0.8);
var greenMask = treeFraction.gte(0.8);

// 4. Visualise reference areas
Map.addLayer(
  urbanMask.selfMask().updateMask(commonMask),
  {palette: ['D73027']},
  'Built-up Reference Areas', true
);

Map.addLayer(
  greenMask.selfMask().updateMask(commonMask),
  {palette: ['006400']},
  'Tree-covered Reference Areas', true
);

// 5. Calculate temperature statistics
function referenceStats(lst, mask) {

  return lst.updateMask(mask).reduceRegion({
    reducer: ee.Reducer.mean().combine({
      reducer2: ee.Reducer.count(),
      sharedInputs: true
    }),
    geometry: mumbai,
    scale: 100,
    crs: 'EPSG:32643',
    maxPixels: 1e9,
    tileScale: 4
  });
}

// 6. Calculate temperature contrast for each year
function heatContrast(year, lst) {

  var urbanStats = referenceStats(lst, urbanMask);
  var greenStats = referenceStats(lst, greenMask);

  var urbanTemp = ee.Number(urbanStats.get('LST_mean'));
  var greenTemp = ee.Number(greenStats.get('LST_mean'));

  return ee.Feature(null, {
    'Year': year,
    'Built_up_LST': urbanTemp,
    'Tree_cover_LST': greenTemp,
    'Temperature_Contrast': urbanTemp.subtract(greenTemp),
    'Built_up_Pixels': urbanStats.get('LST_count'),
    'Tree_cover_Pixels': greenStats.get('LST_count')
  });
}

// 7. Reuse existing comparable temperature maps
var heatResults = ee.FeatureCollection([
  heatContrast(2015, comparable2015),
  heatContrast(2020, comparable2020),
  heatContrast(2025, comparable2025)
]);

print('Urban Heat Contrast Results:', heatResults);

// 8. Generate comparative temperature chart
var heatChart = ui.Chart.feature.byFeature(
  heatResults,
  'Year',
  ['Built_up_LST', 'Tree_cover_LST']
)
.setChartType('ColumnChart')
.setOptions({
  title: 'Built-up vs Tree-covered Surface Temperature',
  hAxis: {title: 'Year'},
  vAxis: {title: 'Land Surface Temperature (C)'},
  colors: ['#D73027', '#006400'],
  legend: {position: 'top'}
});

print(heatChart);

print('Phase 7: Urban heat contrast assessment created');

// PHASE 7.4: Reference Pixel Coverage Verification

print('Reference years:',
  heatResults.aggregate_array('Year'));

print('Built-up pixel counts:',
  heatResults.aggregate_array('Built_up_Pixels'));

print('Tree-covered pixel counts:',
  heatResults.aggregate_array('Tree_cover_Pixels'));

/************************************************************
 PHASE 8: Satellite-Based Temperature Animation
 Mumbai, 2015–2025
************************************************************/

// 1. Prepare temperature animation frames
function createFrame(image, year) {

  return image.visualize(lstVis)
    .unmask(0)
    .clip(mumbai)
    .set('Year', year)
    .set('system:time_start',
      ee.Date.fromYMD(year, 5, 1).millis());
}

// 2. Reuse existing comparable temperature maps
var animationFrames = ee.ImageCollection.fromImages([
  createFrame(comparable2015, 2015),
  createFrame(comparable2020, 2020),
  createFrame(comparable2025, 2025)
]).sort('system:time_start');

// 3. Define animation parameters
var animationParams = {
  region: mumbai,
  dimensions: 768,
  crs: 'EPSG:32643',
  framesPerSecond: 1,
  format: 'gif'
};

// 4. Display animation in Console
print('Mumbai LST Animation: 2015-2025');

print(ui.Thumbnail(animationFrames, animationParams));

// 5. Generate downloadable GIF
print('Download Mumbai Temperature Animation:',
  animationFrames.getVideoThumbURL(animationParams));

print('Phase 8: Satellite animation created');

/************************************************************
 PHASE 9.1: Export Satellite Data for QGIS Analysis
************************************************************/

// 1. Define a reusable GeoTIFF export function
function exportRaster(image, name) {

  Export.image.toDrive({
    image: image.toFloat().unmask(-9999, false),
    description: name,
    folder: 'Mumbai_Climate_Risk_QGIS',
    fileNamePrefix: name,
    region: mumbai,
    scale: 100,
    crs: 'EPSG:32643',
    maxPixels: 1e9,
    fileFormat: 'GeoTIFF',
    formatOptions: {
      noData: -9999
    }
  });
}

// 2. Export existing satellite analysis results
exportRaster(lst2025, 'Mumbai_LST_2025');

exportRaster(ndvi2025, 'Mumbai_NDVI_2025');

exportRaster(ndbi2025, 'Mumbai_NDBI_2025');

exportRaster(change2015_2025, 'Mumbai_LST_Change_2015_2025');

exportRaster(count2025, 'Mumbai_Valid_Observations_2025');

print('Phase 9.1: QGIS export tasks created');

// ==================================================
// PHASE 10.1: FLOOD HAZARD - TERRAIN ANALYSIS
// ==================================================

// 1. Load elevation data
var floodDEM = ee.Image('USGS/SRTMGL1_003')
  .select('elevation');

// 2. Extract elevation and calculate terrain slope
var floodElevation = floodDEM
  .clip(mumbai)
  .rename('Elevation');

var floodSlope = ee.Terrain.slope(floodDEM)
  .clip(mumbai)
  .rename('Slope');

// 3. Elevation visualization
var elevationVis = {
  min: 0,
  max: 100,
  palette: [
    '08306B', '4292C6', 'FFFFBF',
    'FDAE61', 'A6611A'
  ]
};

// 4. Slope visualization
var slopeVis = {
  min: 0,
  max: 20,
  palette: [
    '08306B', '74ADD1', 'FFFFBF',
    'FDAE61', 'A50026'
  ]
};

// 5. Display terrain layers
Map.addLayer(
  floodElevation,
  elevationVis,
  'Flood - Elevation (m)',
  true
);

Map.addLayer(
  floodSlope,
  slopeVis,
  'Flood - Slope (degrees)',
  false
);

// 6. Calculate terrain statistics
var terrainStats = floodElevation
  .addBands(floodSlope)
  .reduceRegion({
    reducer: ee.Reducer.minMax()
      .combine({
        reducer2: ee.Reducer.mean(),
        sharedInputs: true
      }),
    geometry: mumbai,
    scale: 30,
    crs: 'EPSG:32643',
    maxPixels: 1e9,
    tileScale: 4
  });

print('Flood Terrain Statistics:', terrainStats);

print('Phase 10.1: Terrain analysis created');


// ==================================================
// PHASE 10.2: HISTORICAL FLOOD EVIDENCE AND WATER MASK
// ==================================================

// 1. Identify permanent surface water
var floodWater = ee.Image(
  'JRC/GSW1_4/GlobalSurfaceWater'
);

var floodPermanentWater = floodWater
  .select('seasonality')
  .unmask(0)
  .eq(12)
  .clip(mumbai)
  .rename('Permanent_Water');

// 2. Mask identified permanent water from terrain
var floodLandMask = floodPermanentWater.eq(0);

var floodLandElevation = floodElevation
  .updateMask(floodLandMask);

var floodLandSlope = floodSlope
  .updateMask(floodLandMask);

// 3. Retrieve historical flood events
var historicalFloods = ee.ImageCollection(
  'GLOBAL_FLOOD_DB/MODIS_EVENTS/V1'
).filterBounds(mumbai);

print('Historical flood event footprints:',
  historicalFloods.size());

// 4. Extract observed flood inundation
var floodEventImages = historicalFloods.map(function(img) {

  return img.select('flooded')
    .updateMask(img.select('jrc_perm_water').eq(0))
    .updateMask(img.select('clear_views').gt(0))
    .rename('Flood_Count')
    .clip(mumbai);
});

// 5. Handle possible absence of historical events
var emptyFlood = ee.Image.constant(0)
  .rename('Flood_Count')
  .updateMask(ee.Image.constant(0));

var safeFloodCollection = floodEventImages.merge(
  ee.ImageCollection.fromImages([emptyFlood])
);

// 6. Calculate historical flood counts and coverage
var floodObservationCount = safeFloodCollection
  .count()
  .rename('Observed_Events')
  .clip(mumbai)
  .updateMask(floodLandMask);

var historicalFloodCount = safeFloodCollection
  .sum()
  .rename('Flood_Count')
  .clip(mumbai)
  .updateMask(floodLandMask)
  .updateMask(floodObservationCount.gt(0));

// 7. Display results
Map.addLayer(
  floodPermanentWater.selfMask(),
  {palette: ['08306B']},
  'Flood - Permanent Water',
  false
);

Map.addLayer(
  floodLandElevation,
  elevationVis,
  'Flood - Water-masked Elevation',
  false
);

Map.addLayer(
  historicalFloodCount.selfMask(),
  {
    min: 1,
    max: 5,
    palette: ['FFFFB2', 'FECC5C', 'FD8D3C',
              'F03B20', 'BD0026']
  },
  'Flood - Historical Inundation',
  true
);

// 8. Summarise historical flood evidence
var historicalFloodStats = historicalFloodCount
  .addBands(floodObservationCount)
  .reduceRegion({
    reducer: ee.Reducer.max(),
    geometry: mumbai,
    scale: 250,
    crs: 'EPSG:32643',
    maxPixels: 1e9,
    tileScale: 4
  });

print('Historical Flood Statistics:',
  historicalFloodStats);

print('Phase 10.2: Historical flood analysis created');

// ==================================================
// PHASE 10.3: FLOOD SUSCEPTIBILITY AND QGIS EXPORT
// ==================================================

// 1. Normalize elevation susceptibility
var elevationScore = floodLandElevation
  .clamp(0, 20)
  .divide(20)
  .multiply(-1)
  .add(1)
  .rename('Elevation_Score');

// 2. Normalize slope susceptibility
var slopeScore = floodLandSlope
  .clamp(0, 5)
  .divide(5)
  .multiply(-1)
  .add(1)
  .rename('Slope_Score');

// 3. Calculate terrain-based susceptibility index
var floodSusceptibility = elevationScore
  .multiply(0.5)
  .add(slopeScore.multiply(0.5))
  .rename('Flood_Susceptibility');

// 4. Historical observed flood fraction
// Require at least three observed events per pixel
var historicalFloodFraction = historicalFloodCount
  .divide(floodObservationCount)
  .updateMask(floodObservationCount.gte(3))
  .rename('Observed_Flood_Fraction');

// 5. Display susceptibility map
Map.addLayer(
  floodSusceptibility,
  {
    min: 0,
    max: 1,
    palette: [
      'FFFFCC', 'A1DAB4', '41B6C4',
      '225EA8', '081D58'
    ]
  },
  'Flood - Terrain Susceptibility',
  true
);

// 6. Display historical flood fraction
Map.addLayer(
  historicalFloodFraction,
  {
    min: 0,
    max: 1,
    palette: ['FFFFFF', '74ADD1', '08306B']
  },
  'Flood - Historical Observed Fraction',
  false
);

// 7. Calculate susceptibility statistics
var susceptibilityStats = floodSusceptibility
  .reduceRegion({
    reducer: ee.Reducer.minMax()
      .combine({
        reducer2: ee.Reducer.mean(),
        sharedInputs: true
      }),
    geometry: mumbai,
    scale: 30,
    crs: 'EPSG:32643',
    maxPixels: 1e9,
    tileScale: 4
  });

print('Flood Susceptibility Statistics:',
  susceptibilityStats);

// 8. Prepare terrain raster package
var floodTerrainPackage = floodLandElevation
  .addBands(floodLandSlope)
  .addBands(elevationScore)
  .addBands(slopeScore)
  .addBands(floodSusceptibility)
  .toFloat();

// 9. Prepare historical flood raster package
var floodHistoricalPackage = historicalFloodCount
  .addBands(floodObservationCount)
  .addBands(historicalFloodFraction)
  .toFloat();

// 10. Export terrain indicators at 30 m
Export.image.toDrive({
  image: floodTerrainPackage.unmask(-9999),
  description: 'Mumbai_Flood_Terrain_Indicators',
  folder: 'Mumbai_Flood_QGIS',
  fileNamePrefix: 'Mumbai_Flood_Terrain_Indicators',
  region: mumbai,
  scale: 30,
  crs: 'EPSG:32643',
  maxPixels: 1e9,
  fileFormat: 'GeoTIFF',
  formatOptions: {
    noData: -9999
  }
});

// 11. Export historical evidence at 250 m
Export.image.toDrive({
  image: floodHistoricalPackage.unmask(-9999),
  description: 'Mumbai_Historical_Flood_Evidence',
  folder: 'Mumbai_Flood_QGIS',
  fileNamePrefix: 'Mumbai_Historical_Flood_Evidence',
  region: mumbai,
  scale: 250,
  crs: 'EPSG:32643',
  maxPixels: 1e9,
  fileFormat: 'GeoTIFF',
  formatOptions: {
    noData: -9999
  }
});

print('Phase 10.3: Flood susceptibility and exports created');

// ==================================================
// PHASE 11.1: POPULATION EXPOSURE ASSESSMENT
// ==================================================

// 1. Load GHSL 2025 population projection
var populationSource2025 = ee.Image(
  'JRC/GHSL/P2023A/GHS_POP/2025'
).select('population_count');

// 2. Preserve the native population grid
var populationProjection = populationSource2025
  .projection().getInfo();

// 3. Extract Mumbai population data
var population2025 = populationSource2025
  .updateMask(populationSource2025.gte(0))
  .clip(mumbai)
  .rename('Population_2025');

// 4. Population visualization
var populationVis = {
  min: 0,
  max: 1000,
  palette: [
    'FFFFCC',
    'FED976',
    'FD8D3C',
    'E31A1C',
    '800026'
  ]
};

Map.addLayer(
  population2025.updateMask(population2025.gt(0)),
  populationVis,
  'Population - 2025',
  true
);

// 5. Calculate preliminary population statistics
var populationStats = population2025.reduceRegion({
  reducer: ee.Reducer.sum().combine({
    reducer2: ee.Reducer.max(),
    sharedInputs: true
  }),
  geometry: mumbai,
  crs: populationProjection.crs,
  crsTransform: populationProjection.transform,
  maxPixels: 1e9,
  tileScale: 4
});

print('Population Statistics 2025:',
  populationStats);

print('Population native projection:',
  populationProjection);

// 6. Export population raster without changing grid
Export.image.toDrive({
  image: population2025.toFloat().unmask(-9999),
  description: 'Mumbai_Population_2025',
  folder: 'Mumbai_Population_QGIS',
  fileNamePrefix: 'Mumbai_Population_2025',
  region: mumbai,
  crs: populationProjection.crs || populationProjection.wkt,
  crsTransform: populationProjection.transform,
  maxPixels: 1e9,
  fileFormat: 'GeoTIFF',
  formatOptions: {
    noData: -9999
  }
});

print('Phase 11.1: Population analysis created');

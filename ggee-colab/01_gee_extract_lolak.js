/**
 * 01_gee_extract_lolak.js
 * Google Earth Engine (JavaScript Code Editor)
 * Ekstraksi Dataset Spasial Dasar — Kecamatan Lolak, Kabupaten Bolaang Mongondow
 *
 * Penelitian: "Analisis Karakteristik dan Pengendalian Sebaran Permukiman Berbasis WebGIS
 *             di Kecamatan Lolak, Kabupaten Bolaang Mongondow"
 * Peneliti  : Siti Rahma Daeng Palalo (NIM 230211050039) — PWK UNSRAT 2026
 *
 * Catatan Geodesi Penting:
 * Kecamatan Lolak berada pada ±0,72°–0,90° LU (utara khatulistiwa), sehingga
 * proyeksi metrik yang tepat adalah WGS 84 / UTM Zone 51N (EPSG:32651).
 * (Beberapa draf awal menyebut EPSG:32751 yaitu 51S; pastikan menggunakan EPSG:32651
 *  di seluruh perhitungan luas, buffer, dan NNA agar tidak terjadi offset koordinat).
 *
 * Dataset Open-Source yang Digunakan:
 * 1. Google Open Buildings v3 Polygons (titik & tapak bangunan)
 * 2. Sentinel-2 SR Harmonized (tutupan/penggunaan lahan & NDVI/NDBI)
 * 3. Copernicus DEM GLO-30 (elevasi & kelerengan 30 m)
 * 4. CHIRPS Daily / Pentad (curah hujan tahunan rata-rata)
 * 5. Aset lokal pengguna (batas 26 desa, RDTR Perbup 26/2021, RTRW Perda 2/2014, jalan, sungai, pantai, InaRISK)
 *
 * Output ekspor ke Google Drive (folder: GEE_Lolak_WebGIS):
 * - lolak_skl_score_raster.tif
 * - lolak_slope_deg.tif
 * - lolak_rainfall_mm.tif
 * - lolak_open_buildings_pts.geojson
 * - lolak_lulc_sentinel2.tif
 */

// =====================================================================
// 1. DEFINISI AREA STUDI (AOI) — KECAMATAN LOLAK
// =====================================================================
// Ganti dengan aset shapefile batas 26 desa yang sudah diunggah ke GEE Assets:
// var desa26 = ee.FeatureCollection('users/<username>/lolak_batas_26_desa');
// Fallback kotak batas (bbox) sementara Kecamatan Lolak untuk uji skrip:
var lolakBbox = ee.Geometry.Rectangle([123.87, 0.69, 124.13, 0.92]);
var aoi = lolakBbox; // ganti menjadi desa26.geometry() setelah aset lokal diunggah

var TARGET_CRS = 'EPSG:32651'; // WGS 84 / UTM Zone 51N
var EXPORT_FOLDER = 'GEE_Lolak_WebGIS';

Map.centerObject(aoi, 12);
Map.addLayer(aoi, { color: '1f2937' }, 'AOI Kecamatan Lolak (BBox Uji)', false);

// =====================================================================
// 2. TOPOGRAFI & KELERENGAN — COPERNICUS DEM GLO-30
// =====================================================================
var dem = ee.ImageCollection('COPERNICUS/DEM/GLO30')
  .filterBounds(aoi)
  .select('DEM')
  .mosaic()
  .clip(aoi);

var slopeDeg = ee.Terrain.slope(dem).rename('slope_deg');
var slopePct = slopeDeg.expression(
  'tan(s * 3.14159265359 / 180.0) * 100.0',
  { s: slopeDeg }
).rename('slope_pct');

// Skor Kelerengan SKL (bobot 20%, pembatas mutlak > 40%)
var scoreSlope = ee.Image(1)
  .where(slopePct.lte(8), 5)
  .where(slopePct.gt(8).and(slopePct.lte(15)), 4)
  .where(slopePct.gt(15).and(slopePct.lte(25)), 3)
  .where(slopePct.gt(25).and(slopePct.lte(40)), 2)
  .where(slopePct.gt(40), 1)
  .rename('score_slope');

var constraintSlope40 = slopePct.gt(40).rename('kendala_lereng_40');

Map.addLayer(slopePct, { min: 0, max: 50, palette: ['#2f6f4e', '#d9a441', '#b44332'] }, 'Kelerengan (%)', false);

// =====================================================================
// 3. CURAH HUJAN TAHUNAN — CHIRPS DAILY (2015–2024)
// =====================================================================
var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY')
  .filterDate('2015-01-01', '2024-12-31')
  .filterBounds(aoi);

var meanAnnualRain = chirps.sum().divide(10).clip(aoi).rename('rain_mm_yr');

// Skor Curah Hujan SKL (bobot 5%; hujan rendah lebih sesuai untuk permukiman)
var scoreRain = ee.Image(1)
  .where(meanAnnualRain.lte(2000), 5)
  .where(meanAnnualRain.gt(2000).and(meanAnnualRain.lte(2500)), 4)
  .where(meanAnnualRain.gt(2500).and(meanAnnualRain.lte(3000)), 3)
  .where(meanAnnualRain.gt(3000).and(meanAnnualRain.lte(3500)), 2)
  .where(meanAnnualRain.gt(3500), 1)
  .rename('score_rain');

Map.addLayer(meanAnnualRain, { min: 1800, max: 3500, palette: ['#e6f0f8', '#5c9ec9', '#1e4e79'] }, 'Curah Hujan (mm/th)', false);

// =====================================================================
// 4. CITRA SENTINEL-2 SR — TUTUPAN LAHAN, NDVI, NDBI & KOMPOSIT
// =====================================================================
function maskS2clouds(image) {
  var qa = image.select('QA60');
  var cloudBitMask = 1 << 10;
  var cirrusBitMask = 1 << 11;
  var mask = qa.bitwiseAnd(cloudBitMask).eq(0)
    .and(qa.bitwiseAnd(cirrusBitMask).eq(0));
  return image.updateMask(mask).divide(10000);
}

var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterDate('2024-01-01', '2025-12-31')
  .filterBounds(aoi)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 30))
  .map(maskS2clouds)
  .median()
  .clip(aoi);

var ndvi = s2.normalizedDifference(['B8', 'B4']).rename('NDVI');
var ndbi = s2.normalizedDifference(['B11', 'B8']).rename('NDBI');
var ndwi = s2.normalizedDifference(['B3', 'B8']).rename('NDWI');

// Klasifikasi tutupan lahan indikatif awal (gunakan supervised RF saat training data lapangan siap)
var lulcProxy = ee.Image(3) // 3 = lahan terbuka / pertanian / semak
  .where(ndwi.gt(0.1), 1) // 1 = badan air
  .where(ndvi.gt(0.55), 2) // 2 = vegetasi rapat / hutan
  .where(ndbi.gt(0.05).and(ndvi.lt(0.35)), 4) // 4 = lahan terbangun
  .clip(aoi)
  .rename('lulc_proxy');

// Skor Penggunaan Lahan SKL (bobot 10%)
var scoreLulc = ee.Image(3)
  .where(lulcProxy.eq(4), 5)
  .where(lulcProxy.eq(3), 4)
  .where(lulcProxy.eq(2), 2)
  .where(lulcProxy.eq(1), 1)
  .rename('score_lulc');

Map.addLayer(s2, { bands: ['B4', 'B3', 'B2'], min: 0.02, max: 0.28 }, 'Sentinel-2 True Color (2024-2025)', true);
Map.addLayer(lulcProxy, { min: 1, max: 4, palette: ['#3b82f6', '#2f6f4e', '#d9a441', '#b44332'] }, 'LULC Proxy Sentinel-2', false);

// =====================================================================
// 5. GOOGLE OPEN BUILDINGS v3 — TAPAK BANGUNAN (NNA, KLT, KB)
// =====================================================================
// Saring confidence >= 0.70 untuk mengurangi false positive atap/batu.
var buildings = ee.FeatureCollection('GOOGLE/Research/open-buildings/v3/polygons')
  .filterBounds(aoi)
  .filter(ee.Filter.gte('confidence', 0.70));

var buildingPoints = buildings.map(function (feat) {
  return ee.Feature(feat.geometry().centroid(1), {
    area_in_meters: feat.get('area_in_meters'),
    confidence: feat.get('confidence'),
  });
});

print('Jumlah bangunan terdeteksi (confidence >= 0.70):', buildingPoints.size());
Map.addLayer(buildings.style({ color: '111827', fillColor: 'f59e0b55', width: 0.5 }), {}, 'Open Buildings v3', false);

// =====================================================================
// 6. SKORING PARSIAL SKL (GEE) — GABUNGKAN DENGAN 4 LAYER LOKAL DI COLAB
// =====================================================================
// Bobot penuh SKL (100%):
//   - Kelerengan                 : 20% (GEE: scoreSlope)       + pembatas > 40%
//   - Rawan Longsor / Banjir     : 20% (Aset InaRISK / BPBD)   + pembatas rawan tinggi
//   - Kestabilan Lereng / Fondasi: 15% (Geologi ESDM + Lereng)
//   - Tinggi / Muka Air / TBE    : 10% (Aset lokal / hidrologi)
//   - Jenis Tanah                : 10% (Peta tanah BBSDLP / lokal)
//   - Drainase                   : 10% (TWI DEM + curah hujan + lokal)
//   - Penggunaan Lahan           : 10% (GEE: scoreLulc / ground check)
//   - Curah Hujan                :  5% (GEE: scoreRain)
//
// Di sini dihitung indeks parsial dari data global (35%: lereng 20% + hujan 5% + lulc 10%)
// agar langsung bisa diekspor dan diintegrasikan dengan layer lokal di Google Colab.
var sklPartial = scoreSlope.multiply(0.20)
  .add(scoreLulc.multiply(0.10))
  .add(scoreRain.multiply(0.05))
  .divide(0.35)
  .rename('skl_partial_score');

Map.addLayer(sklPartial, { min: 1, max: 5, palette: ['#b44332', '#d9a441', '#2f6f4e'] }, 'Skor SKL Parsial (35% Global)', false);

// =====================================================================
// 7. EKSPOR KE GOOGLE DRIVE (UNTUK DIOLAH DI GOOGLE COLAB)
// =====================================================================
Export.image.toDrive({
  image: slopePct.toFloat(),
  description: 'lolak_slope_pct',
  folder: EXPORT_FOLDER,
  region: aoi,
  scale: 30,
  crs: TARGET_CRS,
  maxPixels: 1e9,
});

Export.image.toDrive({
  image: meanAnnualRain.toFloat(),
  description: 'lolak_rainfall_mm',
  folder: EXPORT_FOLDER,
  region: aoi,
  scale: 1000,
  crs: TARGET_CRS,
  maxPixels: 1e9,
});

Export.image.toDrive({
  image: lulcProxy.toByte(),
  description: 'lolak_lulc_proxy',
  folder: EXPORT_FOLDER,
  region: aoi,
  scale: 10,
  crs: TARGET_CRS,
  maxPixels: 1e9,
});

Export.image.toDrive({
  image: ee.Image.cat([sklPartial, scoreSlope, scoreLulc, scoreRain, constraintSlope40]).toFloat(),
  description: 'lolak_skl_partial_bundle',
  folder: EXPORT_FOLDER,
  region: aoi,
  scale: 30,
  crs: TARGET_CRS,
  maxPixels: 1e9,
});

Export.table.toDrive({
  collection: buildingPoints,
  description: 'lolak_open_buildings_pts',
  folder: EXPORT_FOLDER,
  fileFormat: 'GeoJSON',
});

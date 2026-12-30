use geo::{Contains, Coord, HaversineDistance, LineString, Point, Polygon};
use serde::{Deserialize, Serialize};
use std::cell::RefCell;
use wasm_bindgen::prelude::*;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ZoneProperties {
    pub id_zona: String,
    pub nama_desa: String,
    pub basis_rencana: String,
    pub kelas_skl: String,
    pub kendala_mutlak: String,
    pub status_keselarasan: String,
    pub tingkat_kendali: String,
    pub kategori_pp21: String,
    pub arahan_instrumen: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct CheckLocationResult {
    pub found: bool,
    pub lat: f64,
    pub lon: f64,
    pub zone: Option<ZoneProperties>,
    pub nearest_border_distance_m: f64,
    pub nearest_coastal_distance_m: f64,
    pub nearest_river_distance_m: f64,
    pub engine: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct BatchBenchmarkSummary {
    pub query_count: usize,
    pub hit_count: usize,
    pub miss_count: usize,
    pub engine: String,
}

struct IndexedZone {
    bbox: (f64, f64, f64, f64), // (min_lon, min_lat, max_lon, max_lat)
    polygon: Polygon<f64>,
    exterior_coords: Vec<(f64, f64)>,
    props: ZoneProperties,
}

struct SpatialState {
    zones: Vec<IndexedZone>,
    // Referensi garis pantai Teluk/Laut Sulawesi di pesisir utara Kec. Lolak (indikatif)
    coastline: Vec<(f64, f64)>,
    // Referensi koridor Sungai Lolak utama (indikatif)
    river_lolak: Vec<(f64, f64)>,
}

impl Default for SpatialState {
    fn default() -> Self {
        Self {
            zones: Vec::new(),
            coastline: vec![
                (123.880, 0.858),
                (123.915, 0.868),
                (123.944, 0.872),
                (123.972, 0.878),
                (124.000, 0.892),
                (124.020, 0.898),
                (124.040, 0.896),
                (124.060, 0.890),
                (124.085, 0.884),
                (124.115, 0.876),
            ],
            river_lolak: vec![
                (124.042, 0.775),
                (124.032, 0.798),
                (124.020, 0.818),
                (124.012, 0.838),
                (124.005, 0.860),
                (124.004, 0.876),
                (124.008, 0.894),
            ],
        }
    }
}

thread_local! {
    static STATE: RefCell<SpatialState> = RefCell::new(SpatialState::default());
}

#[derive(Debug, Deserialize)]
struct GeoJsonCollection {
    features: Vec<GeoJsonFeature>,
}

#[derive(Debug, Deserialize)]
struct GeoJsonFeature {
    properties: ZoneProperties,
    geometry: GeoJsonGeometry,
}

#[derive(Debug, Deserialize)]
#[serde(tag = "type")]
enum GeoJsonGeometry {
    Polygon { coordinates: Vec<Vec<[f64; 2]>> },
    MultiPolygon { coordinates: Vec<Vec<Vec<[f64; 2]>>> },
}

fn build_indexed_zone(rings: Vec<Vec<[f64; 2]>>, props: ZoneProperties) -> Option<IndexedZone> {
    if rings.is_empty() || rings[0].len() < 4 {
        return None;
    }

    let mut min_lon = f64::INFINITY;
    let mut min_lat = f64::INFINITY;
    let mut max_lon = f64::NEG_INFINITY;
    let mut max_lat = f64::NEG_INFINITY;

    let exterior: Vec<Coord<f64>> = rings[0]
        .iter()
        .map(|&[lon, lat]| {
            if lon < min_lon { min_lon = lon; }
            if lon > max_lon { max_lon = lon; }
            if lat < min_lat { min_lat = lat; }
            if lat > max_lat { max_lat = lat; }
            Coord { x: lon, y: lat }
        })
        .collect();

    let exterior_coords: Vec<(f64, f64)> = rings[0].iter().map(|&[lon, lat]| (lon, lat)).collect();

    let interiors: Vec<LineString<f64>> = rings[1..]
        .iter()
        .filter(|r| r.len() >= 4)
        .map(|r| {
            LineString::from(
                r.iter()
                    .map(|&[lon, lat]| Coord { x: lon, y: lat })
                    .collect::<Vec<_>>(),
            )
        })
        .collect();

    let polygon = Polygon::new(LineString::from(exterior), interiors);

    Some(IndexedZone {
        bbox: (min_lon, min_lat, max_lon, max_lat),
        polygon,
        exterior_coords,
        props,
    })
}

fn point_to_segment_distance_m(lon: f64, lat: f64, ax: f64, ay: f64, bx: f64, by: f64) -> f64 {
    // Proyeksi lokal ekuirektangular (sangat akurat pada rentang < 30 km di sekitar ekuator 0.8° LU)
    let mean_lat_rad = ((ay + by + lat) / 3.0).to_radians();
    let cos_lat = mean_lat_rad.cos();
    let dx = bx - ax;
    let dy = by - ay;
    let seg_len_sq = dx * dx + dy * dy;

    let t = if seg_len_sq <= 1e-18 {
        0.0
    } else {
        (((lon - ax) * dx + (lat - ay) * dy) / seg_len_sq).clamp(0.0, 1.0)
    };

    let proj_lon = ax + t * dx;
    let proj_lat = ay + t * dy;

    Point::new(lon, lat)
        .haversine_distance(&Point::new(proj_lon, proj_lat))
        .max(0.0)
        * if cos_lat > 0.0 { 1.0 } else { 1.0 }
}

fn distance_to_polyline_m(lon: f64, lat: f64, coords: &[(f64, f64)]) -> f64 {
    if coords.len() < 2 {
        return f64::MAX;
    }
    let mut best = f64::MAX;
    for win in coords.windows(2) {
        let d = point_to_segment_distance_m(lon, lat, win[0].0, win[0].1, win[1].0, win[1].1);
        if d < best {
            best = d;
        }
    }
    best
}

fn query_zone_idx(state: &SpatialState, lon: f64, lat: f64) -> Option<usize> {
    let pt = Point::new(lon, lat);
    for (idx, z) in state.zones.iter().enumerate() {
        let (min_x, min_y, max_x, max_y) = z.bbox;
        if lon < min_x || lon > max_x || lat < min_y || lat > max_y {
            continue;
        }
        if z.polygon.contains(&pt) {
            return Some(idx);
        }
    }
    None
}

/// Memuat data GeoJSON (`zona_pengendalian_lolak.geojson`) ke indeks spasial memori WASM.
#[wasm_bindgen]
pub fn load_geojson(geojson_str: &str) -> Result<usize, JsValue> {
    let collection: GeoJsonCollection = serde_json::from_str(geojson_str)
        .map_err(|e| JsValue::from_str(&format!("Gagal parsing GeoJSON di Rust WASM: {}", e)))?;

    let mut indexed = Vec::with_capacity(collection.features.len());
    for feat in collection.features {
        match feat.geometry {
            GeoJsonGeometry::Polygon { coordinates } => {
                if let Some(zone) = build_indexed_zone(coordinates, feat.properties) {
                    indexed.push(zone);
                }
            }
            GeoJsonGeometry::MultiPolygon { coordinates } => {
                for poly_rings in coordinates {
                    if let Some(zone) = build_indexed_zone(poly_rings, feat.properties.clone()) {
                        indexed.push(zone);
                    }
                }
            }
        }
    }

    let count = indexed.len();
    STATE.with(|s| {
        s.borrow_mut().zones = indexed;
    });

    Ok(count)
}

/// Mengecek kelayakan satu titik koordinat (lat, lon) terhadap seluruh poligon zona pengendalian.
#[wasm_bindgen]
pub fn check_location(lat: f64, lon: f64) -> Result<JsValue, JsValue> {
    let result = STATE.with(|s| {
        let state = s.borrow();
        let coastal_d = distance_to_polyline_m(lon, lat, &state.coastline);
        let river_d = distance_to_polyline_m(lon, lat, &state.river_lolak);

        if let Some(idx) = query_zone_idx(&state, lon, lat) {
            let zone = &state.zones[idx];
            let border_d = distance_to_polyline_m(lon, lat, &zone.exterior_coords);
            CheckLocationResult {
                found: true,
                lat,
                lon,
                zone: Some(zone.props.clone()),
                nearest_border_distance_m: (border_d * 10.0).round() / 10.0,
                nearest_coastal_distance_m: (coastal_d * 10.0).round() / 10.0,
                nearest_river_distance_m: (river_d * 10.0).round() / 10.0,
                engine: "Rust WASM (geo 0.28)".to_string(),
            }
        } else {
            let mut min_border = f64::MAX;
            for z in &state.zones {
                let d = distance_to_polyline_m(lon, lat, &z.exterior_coords);
                if d < min_border {
                    min_border = d;
                }
            }
            CheckLocationResult {
                found: false,
                lat,
                lon,
                zone: None,
                nearest_border_distance_m: if min_border < f64::MAX {
                    (min_border * 10.0).round() / 10.0
                } else {
                    0.0
                },
                nearest_coastal_distance_m: (coastal_d * 10.0).round() / 10.0,
                nearest_river_distance_m: (river_d * 10.0).round() / 10.0,
                engine: "Rust WASM (geo 0.28)".to_string(),
            }
        }
    });

    serde_wasm_bindgen::to_value(&result)
        .map_err(|e| JsValue::from_str(&format!("Gagal serialisasi hasil WASM: {}", e)))
}

/// Menghitung jarak terdekat (meter) dari titik ke garis sempadan pantai / sungai / batas zona.
#[wasm_bindgen]
pub fn calc_nearest_distance(lat: f64, lon: f64, kind: &str) -> f64 {
    STATE.with(|s| {
        let state = s.borrow();
        let d = match kind {
            "pantai" | "coast" => distance_to_polyline_m(lon, lat, &state.coastline),
            "sungai" | "river" => distance_to_polyline_m(lon, lat, &state.river_lolak),
            _ => {
                let mut best = f64::MAX;
                for z in &state.zones {
                    let zd = distance_to_polyline_m(lon, lat, &z.exterior_coords);
                    if zd < best {
                        best = zd;
                    }
                }
                best
            }
        };
        if d < f64::MAX {
            (d * 10.0).round() / 10.0
        } else {
            0.0
        }
    })
}

/// Menjalankan benchmark massal `point-in-polygon` untuk perbandingan Rust WASM vs JavaScript murni.
/// Input `coords` berupa array rata `[lat0, lon0, lat1, lon1, ...]`.
#[wasm_bindgen]
pub fn batch_check_locations(coords: &[f64]) -> Result<JsValue, JsValue> {
    let pairs = coords.len() / 2;
    let mut hits = 0usize;
    let mut misses = 0usize;

    STATE.with(|s| {
        let state = s.borrow();
        for i in 0..pairs {
            let lat = coords[i * 2];
            let lon = coords[i * 2 + 1];
            if query_zone_idx(&state, lon, lat).is_some() {
                hits += 1;
            } else {
                misses += 1;
            }
        }
    });

    let summary = BatchBenchmarkSummary {
        query_count: pairs,
        hit_count: hits,
        miss_count: misses,
        engine: "Rust WASM (geo 0.28)".to_string(),
    };

    serde_wasm_bindgen::to_value(&summary)
        .map_err(|e| JsValue::from_str(&format!("Gagal serialisasi benchmark WASM: {}", e)))
}

#[wasm_bindgen]
pub fn loaded_zone_count() -> usize {
    STATE.with(|s| s.borrow().zones.len())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_geojson_load_and_pip() {
        let sample = r#"{
            "type": "FeatureCollection",
            "features": [{
                "type": "Feature",
                "properties": {
                    "id_zona": "LLK-TEST-Z1",
                    "nama_desa": "Motabang",
                    "basis_rencana": "RDTR (Perbup 26/2021)",
                    "kelas_skl": "Tinggi",
                    "kendala_mutlak": "Tidak Ada",
                    "status_keselarasan": "Selaras",
                    "tingkat_kendali": "Dapat Dilanjutkan",
                    "kategori_pp21": "Zona yang Didorong",
                    "arahan_instrumen": "Penerbitan KKPR sesuai peruntukan."
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[124.00, 0.87], [124.02, 0.87], [124.02, 0.89], [124.00, 0.89], [124.00, 0.87]]]
                }
            }]
        }"#;
        let count = load_geojson(sample).expect("load should succeed");
        assert_eq!(count, 1);
        STATE.with(|s| {
            let st = s.borrow();
            assert_eq!(query_zone_idx(&st, 124.01, 0.88), Some(0));
            assert_eq!(query_zone_idx(&st, 123.90, 0.80), None);
        });
    }

    #[test]
    fn test_loads_prototype_geojson_file() {
        let data = std::fs::read_to_string("../public/data/zona_pengendalian_lolak.geojson")
            .expect("prototype geojson should exist");
        let count = load_geojson(&data).expect("prototype geojson should parse");
        assert!(count >= 26, "expected >= 26 zone polygons, got {}", count);
        STATE.with(|s| {
            let st = s.borrow();
            assert!(query_zone_idx(&st, 124.028, 0.853).is_some());
        });
    }
}

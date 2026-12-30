export type TingkatKendali = 'Dapat Dilanjutkan' | 'Dibatasi' | 'Dikendalikan Ketat';

export interface ZoneProperties {
  id_zona: string;
  nama_desa: string;
  basis_rencana: string;
  kelas_skl: string;
  kendala_mutlak: string;
  status_keselarasan: string;
  tingkat_kendali: TingkatKendali | string;
  kategori_pp21: string;
  arahan_instrumen: string;
  luas_ha_indikatif?: number;
}

export interface ZoneFeature {
  type: 'Feature';
  properties: ZoneProperties;
  geometry:
    | {
        type: 'Polygon';
        coordinates: number[][][];
      }
    | {
        type: 'MultiPolygon';
        coordinates: number[][][][];
      };
}

export interface ZoneFeatureCollection {
  type: 'FeatureCollection';
  name?: string;
  metadata?: {
    data_status?: string;
    crs?: string;
    catatan?: string;
    jumlah_desa?: number;
    jumlah_poligon?: number;
  };
  features: ZoneFeature[];
}

export interface CheckLocationResult {
  found: boolean;
  lat: number;
  lon: number;
  zone: ZoneProperties | null;
  nearest_border_distance_m: number;
  nearest_coastal_distance_m: number;
  nearest_river_distance_m: number;
  engine: string;
  elapsed_ms?: number;
}

export interface BatchBenchmarkSummary {
  query_count: number;
  hit_count: number;
  miss_count: number;
  engine: string;
}

export interface VillageSummary {
  kode_desa: string;
  nama_desa: string;
  basis_rencana: string;
  centroid: [number, number]; // [lat, lon]
  bbox: [number, number, number, number]; // [minLon, minLat, maxLon, maxLat]
  luas_total_ha: number;
  jumlah_bangunan_osm?: number;
  elevasi_rata_m?: number;
  lereng_rata_pct?: number;
  lereng_gt40_pct?: number;
  curah_hujan_mm?: number;
  nna_t: number;
  uji_z: number;
  pola_sebaran: string;
  klt_persen: number;
  kb_unit_ha: number;
  luas_z1_ha: number;
  luas_z2_ha: number;
  luas_z3_ha: number;
  pct_dapat_dilanjutkan: number;
  pct_dibatasi: number;
  pct_dikendalikan_ketat: number;
}

export interface RainfallStation {
  label: string;
  lat: number;
  lon: number;
  mean_annual_mm: number;
}

export interface SummaryDocument {
  metadata: {
    data_status: string;
    sumber_referensi_desa: string;
    catatan_penting: string;
    ringkasan_kecamatan?: {
      total_luas_ha: number;
      total_bangunan_osm: number;
      multi_ring_buffer_jalan_pct: Record<string, number>;
      multi_ring_buffer_sungai_pct: Record<string, number>;
      stasiun_hujan_era5: RainfallStation[];
    };
    validasi_lapangan: {
      status: string;
      target_sampel_per_kelas: number;
      target_oa_persen: number;
      target_kappa: number;
      oa_terukur: number | null;
      kappa_terukur: number | null;
    };
    uji_sus: {
      status: string;
      target_skor: number;
      skor_terukur: number | null;
    };
  };
  desa: VillageSummary[];
}

export interface LayerVisibility {
  zones: boolean;
  villages: boolean;
  planBasis: boolean;
  skl: boolean;
  hydro: boolean;
}

export type BasemapMode = 'positron' | 'topo' | 'satellite' | 'dark' | 'osm';

export interface BenchmarkRow {
  queries: number;
  wasm_ms: number | null;
  js_ms: number;
  wasm_hits: number | null;
  js_hits: number;
  speedup: number | null;
}

import { computed, ref } from 'vue';

export type Locale = 'id' | 'en';

const STORAGE_KEY = 'si-lolak-locale';

function readInitialLocale(): Locale {
  if (typeof window === 'undefined') return 'id';
  const saved = window.localStorage.getItem(STORAGE_KEY);
  return saved === 'en' ? 'en' : 'id';
}

const locale = ref<Locale>(readInitialLocale());

function applyDocumentMeta(lang: Locale) {
  if (typeof document === 'undefined') return;
  document.documentElement.lang = lang;
  document.title =
    lang === 'en'
      ? 'Spatial Control WebGIS: Settlement Suitability & Land Carrying Capacity'
      : 'WebGIS Pengendalian Permukiman: Analisis Spasial & Kelayakan Lahan';
}

applyDocumentMeta(locale.value);

export function setLocale(next: Locale) {
  locale.value = next;
  if (typeof window !== 'undefined') {
    window.localStorage.setItem(STORAGE_KEY, next);
  }
  applyDocumentMeta(next);
}

const TIER_EN: Record<string, string> = {
  'Dapat Dilanjutkan': 'Permitted / Encouraged',
  Dibatasi: 'Restricted',
  'Dikendalikan Ketat': 'Strictly Controlled',
};

const PP21_EN: Record<string, string> = {
  'Zona yang Didorong': 'Encouraged Zone',
  'Zona Kendali Tingkat Sedang': 'Moderate Control Zone',
  'Zona Kendali Ketat': 'Strict Control Zone',
};

const SKL_EN: Record<string, string> = {
  Tinggi: 'High',
  Sedang: 'Moderate',
  Rendah: 'Low',
};

const CONSTRAINT_EN: Record<string, string> = {
  'Tidak Ada': 'None',
  'Lereng >40%': 'Slope >40%',
  'Rawan Banjir Tinggi': 'High Flood Hazard',
  'Sempadan Pantai': 'Coastal Setback',
  'Sempadan Sungai': 'River Setback',
};

const ALIGNMENT_EN: Record<string, string> = {
  Selaras: 'Aligned',
  'Selaras Bersyarat': 'Conditionally Aligned',
  'Tidak Selaras': 'Not Aligned',
  'Konflik Kawasan Lindung': 'Protected Area Conflict',
};

const PATTERN_EN: Record<string, string> = {
  'Mengelompok (Clustered)': 'Clustered',
  'Acak (Random)': 'Random',
  'Menyebar (Dispersed)': 'Dispersed',
  'Sampel Kurang': 'No OSM Sample',
};

const INSTRUMENT_EN_BY_TIER: Record<string, string> = {
  'Dapat Dilanjutkan':
    'Issue spatial utilization approval (KKPR) consistent with zoning designations, provide incentives for basic infrastructure (water supply, drainage, local roads), and guide building intensity under RDTR/RTRW.',
  Dibatasi:
    'Conditional KKPR requiring geotechnical and drainage assessments, building coverage (KDB/KLB) and setback enforcement, and density control below the 200 units/ha threshold (PUPR Reg. 02/2016).',
  'Dikendalikan Ketat':
    'Restrict or prohibit new residential permits (KKPR denied or strictly conditional), apply disincentives, enforce administrative sanctions under Gov. Reg. (PP) No. 21/2021, and implement structural/non-structural hazard mitigation.',
};

const messages = {
  id: {
    brandTitle: 'WebGIS Pengendalian Permukiman',
    subtitle: 'Studi Kasus: Kec. Lolak, Bolaang Mongondow',
    protoBadge: 'Data DEM · OSM · ERA5 Riil',
    wasmActive: 'Rust WASM Aktif',
    jsFallback: 'JS Fallback',
    loadingText: 'Memuat poligon zona Kecamatan Lolak dan menginisialisasi mesin spasial...',
    loadErrorTitle: 'Gagal memuat dataset WebGIS',
    tabs: {
      map: 'Peta',
      villages: 'Rekap Desa',
      data: 'Data & Sumber',
      methodology: 'Metodologi',
      benchmark: 'Benchmark',
      future: 'Saran Lanjutan',
      about: 'Tentang',
    },
    layer: {
      button: 'Layer & Basemap',
      basemap: 'Peta Dasar',
      positron: 'Minimalis',
      topo: 'Topografi',
      satellite: 'Satelit',
      dark: 'Gelap',
      osm: 'Jalan (OSM)',
      thematic: 'Layer Tematik',
      zones: '3 Zona Pengendalian',
      skl: 'Daya Dukung SKL',
      planBasis: 'RDTR (12) vs RTRW (14)',
      villages: 'Label Nama 26 Desa',
      hydro: 'Jalan & Sungai OSM Riil',
      opacity: 'Opasitas Poligon',
    },
    map: {
      ariaLabel: 'Peta interaktif Kecamatan Lolak',
      zoomFull: 'Zoom Penuh',
      northLabel: 'U',
      northAria: 'Penunjuk Arah Utara',
      legendPlanTitle: 'Cakupan Rencana Ruang',
      legendRdtr: 'RDTR Perbup 26/2021 (12 desa)',
      legendRtrw: 'RTRW Perda 2/2014 (14 desa)',
      legendSklTitle: 'Daya Dukung Fisik (SKL)',
      legendSklHigh: 'Tinggi (Sesuai)',
      legendSklMed: 'Sedang (Bersyarat)',
      legendSklLow: 'Rendah / Kendala Mutlak',
      legendZoneTitle: 'Tingkat Pengendalian (PP 21/2021)',
      legendZ1: 'Dapat Dilanjutkan',
      legendZ2: 'Dibatasi',
      legendZ3: 'Dikendalikan Ketat',
      villagePrefix: 'Desa',
    },
    result: {
      heading: 'Cek Kelayakan Lokasi',
      intro: 'Klik titik mana saja pada peta Kecamatan Lolak atau masukkan koordinat GPS di bawah.',
      latLabel: 'Latitude (LU)',
      lonLabel: 'Longitude (BT)',
      checkBtn: 'Periksa Titik',
      gpsBtn: 'Lokasi Saya',
      gpsBusy: 'Mencari...',
      gpsTitle: 'Gunakan lokasi GPS perangkat',
      errInvalidNum: 'Masukkan angka Latitude dan Longitude yang valid.',
      errOutOfRange: 'Koordinat berada di luar rentang geografis yang valid.',
      errNoGeo: 'Browser ini tidak mendukung Geolocation API.',
      errGeoDenied: 'Izin lokasi ditolak atau GPS tidak tersedia. Silakan klik peta atau isi manual.',
      emptyTitle: 'Belum ada titik dipilih',
      emptyDesc:
        'Klik salah satu area desa di peta untuk melihat status pengendalian ruang, daya dukung SKL, dan arahan PP No. 21/2021.',
      outsideTitle: 'Di Luar Poligon Kec. Lolak',
      outsideDesc: 'Titik berada di luar cakupan poligon Kecamatan Lolak. Jarak ke batas zona terdekat adalah',
      codeLabel: 'Kode',
      planBasis: 'Basis Rencana',
      sklLabel: 'Daya Dukung SKL',
      sklClassPrefix: 'Kelas',
      constraintLabel: 'Kendala Mutlak',
      alignmentLabel: 'Keselarasan Ruang',
      instrumentHeading: 'Arahan Instrumen PP No. 21/2021',
      distanceHeading: 'Estimasi Jarak Spasial (WASM)',
      distBorder: 'Batas Zona',
      distCoast: 'Pantai',
      distRiver: 'Sg. Lolak',
      disclaimerStrong: 'Disclaimer:',
      disclaimerBody:
        'Hasil bersifat indikatif pada skala kecamatan/desa dan bukan pengganti persetujuan Kesesuaian Kegiatan Pemanfaatan Ruang (KKPR) resmi Pemerintah Kabupaten Bolaang Mongondow.',
      disclaimerProto: 'Layer dihitung dari data open-source riil (Kemendagri, Terrarium DEM, OSM, ERA5); proksi bencana lokal menunggu validasi BPBD & ground check.',
      enginePrefix: 'Mesin',
      printBtn: 'Cetak / PDF',
      wasmFallbackNote: 'Mode fallback aktif: jalankan npm run wasm:build untuk mengaktifkan modul Rust WASM.',
      engineLoading: 'Memuat mesin spasial...',
      engineJsFallback: 'JavaScript Fallback (WASM belum dikompilasi)',
      engineJsPure: 'JavaScript murni (Ray-Casting)',
    },
    villages: {
      title: 'Rekapitulasi 26 Desa Kecamatan Lolak',
      subtitle:
        'Ringkasan karakteristik sebaran (NNA, Uji Z, KLT, KB) dan komposisi 3 tingkat pengendalian ruang.',
      protoBanner: 'Analisis riil: Kemendagri 71.01.12, Terrarium DEM (~38 m), 7.506 bangunan OSM & ERA5 2015–2024.',
      statAdmin: 'Cakupan Administrasi',
      statUnit: 'Desa',
      statZ1Sub: 'Zona yang Didorong',
      statZ2Sub: 'Kendali Tingkat Sedang',
      statZ3Sub: 'Kendali Ketat / Lindung',
      chartTitle: 'Komposisi zona pengendalian pada 12 desa RDTR vs 14 desa RTRW',
      rdtrGroup: 'RDTR Perbup 26/2021',
      rtrwGroup: 'RTRW Perda 2/2014',
      desaWord: 'desa',
      filterAll: 'Semua',
      searchPlaceholder: 'Cari nama desa atau pola...',
      colVillage: 'Desa',
      colBasis: 'Basis Rencana',
      colArea: 'Luas (ha)',
      colBld: 'Bgn OSM',
      colSlope: 'Lereng (%)',
      colNna: 'NNA (T)',
      colZ: 'Uji Z',
      colPattern: 'Pola Sebaran',
      colKlt: 'KLT (%)',
      colKb: 'KB (u/ha)',
      colShare: 'Proporsi 3 Zona',
      colMap: 'Peta',
      zoomBtn: 'Zoom',
      noMatch: 'Tidak ada desa yang cocok dengan pencarian',
      mrbTitle: 'Orientasi Bangunan: Multi-Ring Buffer (7.506 bangunan OSM)',
      mrbDistCol: 'Kelas Jarak',
      mrbRoadCol: 'Ke Jalan OSM',
      mrbRiverCol: 'Ke Sungai OSM',
      rainTitle: 'Curah Hujan Tahunan Riil (ERA5, 2015–2024)',
      lowSampleNote: 'Catatan: tanda "—" menandakan bangunan belum terpetakan di OpenStreetMap (0–2 unit), bukan nilai nol. Luas & kelerengan dihitung dari batas Kemendagri dan Terrarium DEM (~38 m).',
      haLabel: 'ha total',
    },
    methodology: {
      title: 'Metodologi & Referensi Regulasi',
      subtitle:
        'Dokumentasi transparan pembobotan 8 parameter SKL, Matriks Keputusan Pengendalian (Tabel 3.4), alur kerja Cloud-GIS + Rust WASM, serta status validasi lapangan untuk publikasi ilmiah.',
      sec1Title: '1. Bobot 8 Parameter SKL (Total 100%)',
      colParam: 'Parameter',
      colWeight: 'Bobot',
      colSource: 'Sumber Data',
      colNote: 'Catatan / Pembatas',
      totalLabel: 'Total',
      totalNotePrefix: 'Skrip pengolahan lokal tersedia di',
      sec2Title: '2. Matriks Keputusan Pengendalian (Tabel 3.4)',
      colTier: 'Tingkat Pengendalian',
      colPp21: 'Kategori PP 21/2021',
      colCriteria: 'Kriteria Overlay',
      colInstrument: 'Arahan Instrumen',
      geodesyTitle: 'Catatan Proyeksi Geodesi',
      geodesyText1: 'Kecamatan Lolak berada di lintang',
      geodesyCoords: '±0,65°–0,92° LU',
      geodesyText2:
        '(utara khatulistiwa, BT 123,86°–124,11°). Skrip pendamping GEE/Colab memakai proyeksi metrik',
      geodesyText3: '(WGS 84 / UTM Zone 51N), bukan',
      geodesyText4: '(51S). Pipeline Python lokal memakai proyeksi ekuirektangular lokal di pusat 0,80° LU (galat <0,1% pada ~30 km), lalu seluruh hasil diekspor ke',
      geodesyText5: 'untuk visualisasi WebGIS.',
      valTitle: 'Status Validasi Ilmiah',
      valGround: 'Ground Check (target ≥50 titik/kelas)',
      valPending: 'Menunggu Survei Lapangan',
      valOa: 'Overall Accuracy (target ≥85%)',
      valKappa: 'Koefisien Kappa (target ≥0,80)',
      valSus: 'System Usability Scale (target ≥68)',
      notMeasured: 'Belum diukur',
      sec3Title: '3. Dasar Hukum & Rujukan Kebijakan',
    },
    benchmark: {
      title: 'Benchmark Komputasi Spasial',
      subtitlePrefix: 'Uji empiris point-in-polygon pada',
      subtitlePolys: 'poligon zona',
      subtitleMid: 'Kecamatan Lolak untuk membandingkan kinerja',
      subtitleAnd: 'dan',
      subtitleEnd: 'sesuai protokol validasi kinerja PRD.',
      statusLabel: 'Status Mesin Aktif',
      wasmReadyDesc: 'Modul rust_spatial.wasm terverifikasi aktif. Hasil di bawah diukur langsung oleh browser Anda.',
      wasmMissingDesc: 'Modul WASM belum dikompilasi; menjalankan benchmark JavaScript saja. Kompilasi dengan',
      copied: 'Tersalin',
      copyBtn: 'Salin Tabel Markdown',
      runningBtn: 'Menjalankan...',
      runBtn: 'Jalankan Benchmark (100 / 1.000 / 5.000)',
      colQueries: 'Jumlah Kueri Titik',
      colWasm: 'Rust WASM (ms)',
      colJs: 'JavaScript Murni (ms)',
      colRatio: 'Rasio (JS / WASM)',
      colMatch: 'Verifikasi Hit',
      jsOnlyLabel: 'JS saja',
      matchIdentical: 'Identik',
      matchDiff: 'Berbeda',
      emptyText:
        'Belum ada pengukuran. Klik Jalankan Benchmark untuk mengukur waktu eksekusi riil di browser ini (hasil dapat langsung disalin sebagai tabel Markdown untuk naskah publikasi ilmiah).',
      mdHeaders: '| Jumlah Kueri | Rust WASM (ms) | JavaScript Murni (ms) | Rasio Kecepatan | Konsistensi Hit |',
    },
  },
  en: {
    brandTitle: 'Spatial Control WebGIS',
    subtitle: 'Case Study: Lolak District, Bolaang Mongondow',
    protoBadge: 'Real DEM · OSM · ERA5 Data',
    wasmActive: 'Rust WASM Active',
    jsFallback: 'JS Fallback',
    loadingText: 'Loading Lolak District zoning polygons and initializing spatial engine...',
    loadErrorTitle: 'Failed to load WebGIS dataset',
    tabs: {
      map: 'Map',
      villages: '26 Villages',
      data: 'Data & Sources',
      methodology: 'Methodology',
      benchmark: 'Benchmark',
      future: 'Future Work',
      about: 'About',
    },
    layer: {
      button: 'Layers & Basemap',
      basemap: 'Basemap',
      positron: 'Light Minimal',
      topo: 'Topographic',
      satellite: 'Satellite',
      dark: 'Dark Matter',
      osm: 'Street (OSM)',
      thematic: 'Thematic Layers',
      zones: '3 Control Zones',
      skl: 'Land Capability (SKL)',
      planBasis: 'RDTR (12) vs RTRW (14)',
      villages: '26 Village Labels',
      hydro: 'Real OSM Roads & Rivers',
      opacity: 'Polygon Opacity',
    },
    map: {
      ariaLabel: 'Interactive map of Lolak District',
      zoomFull: 'Fit Extent',
      northLabel: 'N',
      northAria: 'North Arrow',
      legendPlanTitle: 'Spatial Plan Coverage',
      legendRdtr: 'RDTR Perbup 26/2021 (12 villages)',
      legendRtrw: 'RTRW Perda 2/2014 (14 villages)',
      legendSklTitle: 'Physical Land Capability (SKL)',
      legendSklHigh: 'High (Suitable)',
      legendSklMed: 'Moderate (Conditional)',
      legendSklLow: 'Low / Hard Constraint',
      legendZoneTitle: 'Control Level (PP 21/2021)',
      legendZ1: 'Permitted / Encouraged',
      legendZ2: 'Restricted',
      legendZ3: 'Strictly Controlled',
      villagePrefix: 'Village of',
    },
    result: {
      heading: 'Site Suitability Check',
      intro: 'Click any point on the Lolak District map or enter GPS coordinates below.',
      latLabel: 'Latitude (N)',
      lonLabel: 'Longitude (E)',
      checkBtn: 'Check Point',
      gpsBtn: 'My Location',
      gpsBusy: 'Locating...',
      gpsTitle: 'Use device GPS location',
      errInvalidNum: 'Enter valid numeric Latitude and Longitude values.',
      errOutOfRange: 'Coordinates are outside the valid geographic range.',
      errNoGeo: 'This browser does not support the Geolocation API.',
      errGeoDenied: 'Location permission denied or GPS unavailable. Click the map or enter coordinates manually.',
      emptyTitle: 'No point selected',
      emptyDesc:
        'Click any village area on the map to inspect its spatial control tier, land capability (SKL), and PP No. 21/2021 guidance.',
      outsideTitle: 'Outside Lolak District Polygons',
      outsideDesc: 'This point lies outside the Lolak District polygon coverage. Distance to the nearest zone boundary is',
      codeLabel: 'Code',
      planBasis: 'Spatial Plan Basis',
      sklLabel: 'Land Capability (SKL)',
      sklClassPrefix: 'Class',
      constraintLabel: 'Hard Constraint',
      alignmentLabel: 'Spatial Alignment',
      instrumentHeading: 'Policy Guidance (Gov. Reg. No. 21/2021)',
      distanceHeading: 'Spatial Distance Estimates (WASM)',
      distBorder: 'Zone Edge',
      distCoast: 'Coastline',
      distRiver: 'Lolak River',
      disclaimerStrong: 'Disclaimer:',
      disclaimerBody:
        'Results are indicative at the district/village scale and do not replace official spatial utilization approval (KKPR) from the Bolaang Mongondow Regency Government.',
      disclaimerProto: 'Layers are computed from real open-source data (Kemendagri, Terrarium DEM, OSM, ERA5); local hazard proxies await BPBD verification & field ground check.',
      enginePrefix: 'Engine',
      printBtn: 'Print / PDF',
      wasmFallbackNote: 'Fallback mode active: run npm run wasm:build to enable the Rust WASM module.',
      engineLoading: 'Loading spatial engine...',
      engineJsFallback: 'JavaScript Fallback (WASM not built)',
      engineJsPure: 'Pure JavaScript (Ray-Casting)',
    },
    villages: {
      title: '26-Village Summary: Lolak District',
      subtitle:
        'Overview of settlement distribution metrics (NNA, Z-score, KLT, KB) and composition of the 3 spatial control zones.',
      protoBanner: 'Real analysis: Kemendagri 71.01.12, Terrarium DEM (~38 m), 7,506 OSM buildings & ERA5 2015–2024.',
      statAdmin: 'Administrative Coverage',
      statUnit: 'Villages',
      statZ1Sub: 'Encouraged Zone',
      statZ2Sub: 'Moderate Control Zone',
      statZ3Sub: 'Strict Control / Protected',
      chartTitle: 'Control zone composition across 12 RDTR villages vs 14 RTRW villages',
      rdtrGroup: 'RDTR Perbup 26/2021',
      rtrwGroup: 'RTRW Perda 2/2014',
      desaWord: 'villages',
      filterAll: 'All',
      searchPlaceholder: 'Search village name or pattern...',
      colVillage: 'Village',
      colBasis: 'Plan Basis',
      colArea: 'Area (ha)',
      colBld: 'OSM Bld',
      colSlope: 'Slope (%)',
      colNna: 'NNA (T)',
      colZ: 'Z-Score',
      colPattern: 'Pattern',
      colKlt: 'KLT (%)',
      colKb: 'KB (u/ha)',
      colShare: '3-Zone Share',
      colMap: 'Map',
      zoomBtn: 'Zoom',
      noMatch: 'No villages match the search query',
      mrbTitle: 'Building Orientation: Multi-Ring Buffer (7,506 OSM buildings)',
      mrbDistCol: 'Distance Band',
      mrbRoadCol: 'To OSM Roads',
      mrbRiverCol: 'To OSM Rivers',
      rainTitle: 'Observed Annual Rainfall (ERA5, 2015–2024)',
      lowSampleNote: 'Note: "—" indicates villages with 0–2 mapped buildings in OpenStreetMap (unmapped coverage, not a true zero). Area and slope are measured from Kemendagri boundaries and Terrarium DEM (~38 m).',
      haLabel: 'ha total',
    },
    methodology: {
      title: 'Methodology & Regulatory Basis',
      subtitle:
        'Transparent documentation of the 8-parameter SKL weighting scheme, Control Decision Matrix (Table 3.4), Cloud-GIS + Rust WASM pipeline, and field validation status for peer-reviewed publication.',
      sec1Title: '1. Eight-Parameter SKL Weights (Total 100%)',
      colParam: 'Parameter',
      colWeight: 'Weight',
      colSource: 'Data Source',
      colNote: 'Notes / Hard Constraint',
      totalLabel: 'Total',
      totalNotePrefix: 'Local analysis scripts are in',
      sec2Title: '2. Control Decision Matrix (Table 3.4)',
      colTier: 'Control Tier',
      colPp21: 'PP 21/2021 Category',
      colCriteria: 'Overlay Criteria',
      colInstrument: 'Policy Instruments',
      geodesyTitle: 'Geodetic Projection Note',
      geodesyText1: 'Lolak District lies north of the equator at',
      geodesyCoords: '±0.65°–0.92° N',
      geodesyText2:
        '(longitude 123.86°–124.11° E). The companion GEE/Colab scripts use',
      geodesyText3: '(WGS 84 / UTM Zone 51N), rather than',
      geodesyText4: '(51S). The local Python pipeline uses a local equirectangular metric projection centered at 0.80° N (error <0.1% across ~30 km), before exporting to',
      geodesyText5: 'for WebGIS rendering.',
      valTitle: 'Scientific Validation Status',
      valGround: 'Ground Check (target ≥50 pts/class)',
      valPending: 'Awaiting Field Survey',
      valOa: 'Overall Accuracy (target ≥85%)',
      valKappa: "Cohen's Kappa (target ≥0.80)",
      valSus: 'System Usability Scale (target ≥68)',
      notMeasured: 'Not measured yet',
      sec3Title: '3. Legal & Policy References',
    },
    benchmark: {
      title: 'Spatial Computation Benchmark',
      subtitlePrefix: 'Empirical point-in-polygon benchmark over',
      subtitlePolys: 'zone polygons',
      subtitleMid: 'in Lolak District comparing',
      subtitleAnd: 'and',
      subtitleEnd: 'under the PRD performance protocol.',
      statusLabel: 'Active Engine Status',
      wasmReadyDesc: 'rust_spatial.wasm is loaded and active. Measurements below run live in your browser.',
      wasmMissingDesc: 'WASM module is not compiled; running JavaScript benchmark only. Build with',
      copied: 'Copied',
      copyBtn: 'Copy Markdown Table',
      runningBtn: 'Running...',
      runBtn: 'Run Benchmark (100 / 1,000 / 5,000)',
      colQueries: 'Point Queries',
      colWasm: 'Rust WASM (ms)',
      colJs: 'Pure JavaScript (ms)',
      colRatio: 'Speedup (JS / WASM)',
      colMatch: 'Hit Verification',
      jsOnlyLabel: 'JS only',
      matchIdentical: 'Identical',
      matchDiff: 'Mismatch',
      emptyText:
        'No measurements yet. Click Run Benchmark to measure real client-side latency in this browser (ready to copy as a Markdown table for your manuscript).',
      mdHeaders: '| Point Queries | Rust WASM (ms) | Pure JavaScript (ms) | Speedup Ratio | Hit Consistency |',
    },
  },
} as const;

export function useI18n() {
  const t = computed(() => messages[locale.value]);
  const isEn = computed(() => locale.value === 'en');

  const trTier = (val: string) => (locale.value === 'en' ? TIER_EN[val] ?? val : val);
  const trPp21 = (val: string) => (locale.value === 'en' ? PP21_EN[val] ?? val : val);
  const trSkl = (val: string) => (locale.value === 'en' ? SKL_EN[val] ?? val : val);
  const trConstraint = (val: string) => (locale.value === 'en' ? CONSTRAINT_EN[val] ?? val : val);
  const trAlignment = (val: string) => (locale.value === 'en' ? ALIGNMENT_EN[val] ?? val : val);
  const trPattern = (val: string) =>
    locale.value === 'en' ? PATTERN_EN[val] ?? val : val.replace(/\s*\(.+\)/, '');
  const trInstrument = (tier: string, rawText: string) =>
    locale.value === 'en' ? INSTRUMENT_EN_BY_TIER[tier] ?? rawText : rawText;

  return {
    locale,
    isEn,
    t,
    setLocale,
    trTier,
    trPp21,
    trSkl,
    trConstraint,
    trAlignment,
    trPattern,
    trInstrument,
  };
}

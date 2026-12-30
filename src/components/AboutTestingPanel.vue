<script setup lang="ts">
import { computed } from 'vue';
import type { SummaryDocument } from '../types/spatial';
import { useI18n } from '../composables/useI18n';

const props = defineProps<{
  summary: SummaryDocument | null;
  wasmActive: boolean;
  zoneCount: number;
}>();

const emit = defineEmits<{
  (e: 'open-benchmark'): void;
}>();

const { isEn } = useI18n();

const noveltyItems = computed(() =>
  isEn.value
    ? [
        {
          title: 'Urban & Regional Planning Substance',
          desc: 'Integrates existing settlement pattern (NNA + Z-score with 500 m edge-effect correction, KLT/KB, Multi-Ring Buffer), 8-parameter SKL carrying capacity, and cross-plan alignment (12 RDTR + 14 RTRW villages) into 3 operational PP No. 21/2021 control zones.',
        },
        {
          title: 'Reproducible Cloud-GIS & Open Data Pipeline',
          desc: 'Replaces proprietary desktop GIS workflows with fully open, scripted geospatial extraction and spatial analysis (Kemendagri boundaries, Terrarium DEM, OpenStreetMap, ERA5 rainfall, plus companion GEE/Colab scripts).',
        },
        {
          title: 'Static Rust WebAssembly Dissemination',
          desc: 'Runs client-side point-in-polygon and setback distance calculations via a pre-compiled Rust WASM module (geo 0.28 + wasm-bindgen) hosted on Vercel static infrastructure with zero recurring server or database cost.',
        },
      ]
    : [
        {
          title: 'Kebaruan Substansi PWK',
          desc: 'Memadukan karakteristik sebaran permukiman (NNA + Uji Z dengan koreksi edge-effect 500 m, KLT/KB, Multi-Ring Buffer), daya dukung 8 parameter SKL, serta keselarasan lintas-dokumen (12 desa RDTR + 14 desa RTRW) menjadi 3 tingkat pengendalian PP No. 21/2021.',
        },
        {
          title: 'Kebaruan Alur Cloud-GIS & Data Terbuka',
          desc: 'Menggantikan software GIS desktop berbayar dengan pipeline terbuka yang dapat direproduksi penuh (batas Kemendagri, Terrarium DEM, OpenStreetMap, ERA5, plus skrip pendamping GEE/Colab).',
        },
        {
          title: 'Kebaruan Teknologi Rust WebAssembly',
          desc: 'Menjalankan uji titik-dalam-poligon dan perhitungan jarak sempadan langsung di browser melalui modul Rust WASM (geo 0.28 + wasm-bindgen) pada hosting statis Vercel tanpa server/database berbayar.',
        },
      ],
);

const blackBoxRows = computed(() =>
  isEn.value
    ? [
        { code: 'FR-01', feature: 'Interactive 3-zone map & 5 basemaps', result: 'Verified (Chrome 1440 & 390)', status: 'ok' },
        { code: 'FR-02', feature: 'Map click, manual lat/lon & GPS input', result: 'Verified in code & UI', status: 'ok' },
        { code: 'FR-03', feature: 'Rust WASM spatial engine (< 10 ms)', result: '0.0138 ms mean kernel (Node v22); <2 ms UI', status: 'ok' },
        { code: 'FR-04', feature: 'Result card & PP No. 21/2021 guidance', result: 'Verified (ID / EN)', status: 'ok' },
        { code: 'FR-05', feature: 'Layer toggles, roads/rivers & opacity', result: 'Verified (372 polygons)', status: 'ok' },
        { code: 'FR-06', feature: '26-village dashboard, sort & zoom', result: 'Verified (100.0% rounding)', status: 'ok' },
        { code: 'FR-07', feature: 'Methodology, SKL weights & data audit', result: 'Verified (0 missing fields)', status: 'ok' },
        { code: 'FR-08', feature: 'Print / Save as PDF site summary', result: '@media print ready (manual check)', status: 'warn' },
      ]
    : [
        { code: 'FR-01', feature: 'Peta interaktif 3 zona & 5 basemap', result: 'Terverifikasi (Chrome 1440 & 390)', status: 'ok' },
        { code: 'FR-02', feature: 'Klik peta, input koordinat & GPS', result: 'Terverifikasi di kode & UI', status: 'ok' },
        { code: 'FR-03', feature: 'Mesin spasial Rust WASM (< 10 ms)', result: 'Rata-rata kernel 0,0138 ms (Node v22); <2 ms UI', status: 'ok' },
        { code: 'FR-04', feature: 'Kartu hasil & arahan PP No. 21/2021', result: 'Terverifikasi (ID / EN)', status: 'ok' },
        { code: 'FR-05', feature: 'Kontrol layer, jalan/sungai & opasitas', result: 'Terverifikasi (372 poligon)', status: 'ok' },
        { code: 'FR-06', feature: 'Dashboard 26 desa, urutkan & zoom', result: 'Terverifikasi (pembulatan 100,0%)', status: 'ok' },
        { code: 'FR-07', feature: 'Metodologi, bobot SKL & audit data', result: 'Terverifikasi (0 field kosong)', status: 'ok' },
        { code: 'FR-08', feature: 'Cetak / simpan PDF ringkasan lokasi', result: 'CSS @media print siap (cek manual)', status: 'warn' },
      ],
);

const engineeringChecks = computed(() => [
  {
    name: isEn.value ? 'Rust Unit Tests (cargo test)' : 'Unit Test Rust (cargo test)',
    value: '2 / 2 passed',
    note: isEn.value ? 'GeoJSON parsing, MultiPolygon, PIP check' : 'Parsing GeoJSON, MultiPolygon, uji PIP',
  },
  {
    name: isEn.value ? 'TypeScript & Production Build' : 'TypeScript & Build Produksi',
    value: '0 errors',
    note: 'vue-tsc --noEmit && vite build (~1.7 s)',
  },
  {
    name: isEn.value ? 'Active WASM Module' : 'Modul WASM Aktif',
    value: props.wasmActive ? (isEn.value ? 'Loaded' : 'Aktif') : 'JS Fallback',
    note: 'rust_spatial_bg.wasm · 224.3 KB (70.7 KB gzip)',
  },
  {
    name: isEn.value ? 'WASM vs JS Hit Parity' : 'Paritas Hit WASM vs JS',
    value: '100% match',
    note: '372 polys: 62 / 605 / 3,079 / 6,057',
  },
]);

// Hasil median yang benar-benar terukur di Node.js v22.22.2 (15 run per ukuran)
// pada dataset riil 372 poligon zona_pengendalian_lolak.geojson (seed deterministik 20260000+n).
const nodeBaseline = [
  { label: 'n = 100', wasm: 0.143, js: 0.115 },
  { label: 'n = 1,000', wasm: 1.734, js: 1.330 },
  { label: 'n = 5,000', wasm: 8.150, js: 6.111 },
  { label: 'n = 10,000', wasm: 16.697, js: 12.196 },
];

const stackGroups = computed(() => [
  {
    title: isEn.value ? 'Geospatial & Climate Data Sources' : 'Sumber Data Geospasial & Iklim',
    items: [
      { name: 'AWS Open Data', role: 'Terrarium DEM (~38 m)', icon: '/assets/icons/aws.svg' },
      { name: 'OpenStreetMap', role: 'Buildings, Roads, Rivers', icon: '/assets/icons/openstreetmap.svg' },
      { name: 'Esri Basemaps', role: 'Gray, Topo, Imagery', icon: '/assets/icons/esri.svg' },
      { name: 'Google Earth Engine', role: 'Companion Cloud Script', icon: '/assets/icons/google-earth.svg' },
      { name: 'Google Colab', role: 'Reproducible Notebook', icon: '/assets/icons/google-colab.svg' },
    ],
  },
  {
    title: isEn.value ? 'Spatial Analytics Pipeline' : 'Pipeline Analitik Spasial',
    items: [
      { name: 'Python 3', role: 'DEM / OSM / ERA5 Pipeline', icon: '/assets/icons/python.svg' },
      { name: 'NumPy', role: 'Gradient Slope & Grid', icon: '/assets/icons/numpy.svg' },
      { name: 'SciPy', role: 'cKDTree NNA & Filter', icon: '/assets/icons/scipy.svg' },
    ],
  },
  {
    title: isEn.value ? 'Client-Side Spatial Engine' : 'Mesin Spasial Sisi Klien',
    items: [
      { name: 'Rust', role: 'geo 0.28 + serde', icon: '/assets/icons/rust.svg' },
      { name: 'WebAssembly', role: 'wasm-bindgen target web', icon: '/assets/icons/webassembly.svg' },
    ],
  },
  {
    title: isEn.value ? 'WebGIS Frontend & Hosting' : 'Antarmuka WebGIS & Hosting',
    items: [
      { name: 'Vue 3', role: 'Composition API UI', icon: '/assets/icons/vue.svg' },
      { name: 'TypeScript', role: 'Strict Type Safety', icon: '/assets/icons/typescript.svg' },
      { name: 'Vite', role: 'Bundler & WASM Assets', icon: '/assets/icons/vitejs.svg' },
      { name: 'Tailwind CSS', role: 'Utility Design Tokens', icon: '/assets/icons/tailwindcss.svg' },
      { name: 'Leaflet', role: 'Interactive Map Canvas', icon: '/assets/icons/leaflet.svg' },
      { name: 'GitHub', role: 'Source & Version Control', icon: '/assets/icons/github.svg' },
      { name: 'Vercel', role: 'Static Hosting & MIME', icon: '/assets/icons/vercel.svg' },
    ],
  },
]);
</script>

<template>
  <article class="mx-auto max-w-[1280px] px-4 py-7 sm:px-6 sm:py-10 lg:px-8">
    <!-- Unified Editorial Header -->
    <header class="border-b border-[#0f172a] pb-6 sm:pb-7">
      <div class="grid gap-6 sm:gap-8 lg:grid-cols-[1.5fr_1fr] lg:items-end">
        <div>
          <h1 class="text-[26px] font-semibold leading-[1.14] tracking-[-0.03em] text-[#0f172a] sm:text-[38px]" style="text-wrap: balance">
            {{ isEn ? 'About This Research & Testing Protocol' : 'Tentang Penelitian & Hasil Pengujian' }}
          </h1>
          <p class="mt-2.5 max-w-[66ch] text-[14.5px] leading-[1.6] text-[#475569] sm:mt-3 sm:text-[15.5px]" style="text-wrap: pretty">
            {{
              isEn
                ? 'An operational WebGIS output of the study “Analysis of Settlement Distribution Characteristics and WebGIS-Based Spatial Control in Lolak District, Bolaang Mongondow Regency.”'
                : 'Luaran operasional penelitian “Analisis Karakteristik dan Pengendalian Sebaran Permukiman Berbasis WebGIS di Kecamatan Lolak, Kabupaten Bolaang Mongondow.”'
            }}
          </p>
        </div>

        <!-- Clean inline authors & publication block (no dark box) -->
        <div class="border-t border-[#e5e7eb] pt-4 text-[13.5px] lg:border-l lg:border-t-0 lg:pl-8 lg:pt-0">
          <p class="text-[11.5px] font-medium text-[#64748b]">
            {{ isEn ? 'Authors · Sam Ratulangi University · December 2026' : 'Penulis · Universitas Sam Ratulangi · Desember 2026' }}
          </p>
          <p class="mt-2 font-semibold text-[#0f172a]">
            Miftahuddin S. Arsyad
            <span class="font-normal text-[#64748b]"> · {{ isEn ? 'Informatics Engineering' : 'Teknik Informatika' }}</span>
          </p>
          <p class="mt-1 font-semibold text-[#0f172a]">
            Siti Rahma Daeng Palalo
            <span class="font-normal text-[#64748b]"> · {{ isEn ? 'Urban & Regional Planning' : 'Perencanaan Wilayah & Kota' }}</span>
          </p>

          <dl class="mt-3.5 space-y-1.5 border-t border-[#e5e7eb] pt-3 text-[12.5px]">
            <div class="flex flex-wrap items-baseline justify-between gap-2">
              <dt class="text-[#64748b]">DOI (CC BY 4.0)</dt>
              <dd>
                <a
                  href="https://doi.org/10.13140/RG.2.2.30684.01923"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="break-all font-mono-num font-medium text-[#0f172a] underline decoration-[#94a3b8] underline-offset-2 transition-colors hover:decoration-[#0f172a] sm:break-normal"
                >
                  10.13140/RG.2.2.30684.01923
                </a>
              </dd>
            </div>
            <div class="flex flex-wrap items-baseline justify-between gap-2">
              <dt class="text-[#64748b]">{{ isEn ? 'Preprint' : 'Publikasi' }}</dt>
              <dd class="flex items-center gap-3">
                <a
                  href="https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="font-medium text-[#0f172a] underline decoration-[#94a3b8] underline-offset-2 transition-colors hover:decoration-[#0f172a]"
                >
                  ResearchGate
                </a>
                <a
                  href="https://github.com/Codift05/web-gis-settlement-spasial"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="font-medium text-[#0f172a] underline decoration-[#94a3b8] underline-offset-2 transition-colors hover:decoration-[#0f172a]"
                >
                  GitHub
                </a>
              </dd>
            </div>
          </dl>
        </div>
      </div>
    </header>

    <div class="mt-12 space-y-14">
      <!-- 3 Layers of Novelty -->
      <section class="editorial-stagger-1">
        <h2 class="mb-4 text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
          {{ isEn ? 'Three layers of research novelty' : 'Tiga lapis kebaruan penelitian' }}
        </h2>
        <div class="divide-y divide-[#e5e7eb] border-y border-[#e5e7eb]">
          <div
            v-for="(item, idx) in noveltyItems"
            :key="item.title"
            class="grid gap-1.5 py-4 sm:grid-cols-[48px_260px_1fr] sm:items-baseline sm:gap-4"
          >
            <p class="font-mono-num text-[13.5px] font-medium text-[#94a3b8]">0{{ idx + 1 }}</p>
            <h3 class="text-[14.5px] font-semibold text-[#0f172a]">{{ item.title }}</h3>
            <p class="text-[14px] leading-[1.6] text-[#475569]">{{ item.desc }}</p>
          </div>
        </div>
      </section>

    <!-- 2. Engineering & Testing Summary -->
    <div class="mb-10 space-y-6">
      <div class="flex flex-wrap items-end justify-between gap-3">
        <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
          {{ isEn ? 'Complete testing & validation overview' : 'Ringkasan metode & hasil pengujian' }}
        </h2>
        <button type="button" class="btn-t btn-t--secondary btn-t--compact" @click="emit('open-benchmark')">
          {{ isEn ? 'Run Live Browser Benchmark' : 'Jalankan Benchmark Langsung' }}
        </button>
      </div>

      <!-- Measured Engineering Checks Strip (flat editorial hairline) -->
      <div class="grid grid-cols-2 gap-x-5 gap-y-5 border-y border-[#e5e7eb] py-5 sm:grid-cols-4 sm:gap-6">
        <div v-for="chk in engineeringChecks" :key="chk.name">
          <p class="text-[12px] text-[#64748b] sm:text-[12.5px]">{{ chk.name }}</p>
          <p class="mt-1 font-mono-num text-[17px] font-semibold text-[#144d34] sm:text-[18px]">{{ chk.value }}</p>
          <p class="mt-0.5 text-[11.5px] text-[#64748b] sm:text-[12px]">{{ chk.note }}</p>
        </div>
      </div>

      <!-- Scientific Visual Strip (flat hairline grid, zero boxed-card clutter) -->
      <div class="grid gap-10 border-y border-[#e5e7eb] py-8 lg:grid-cols-3">
        <!-- 1. Latency Benchmark with scaled axis & reference line -->
        <figure class="flex flex-col">
          <div class="flex items-baseline justify-between gap-2">
            <figcaption class="text-[14.5px] font-semibold text-[#0f172a]">
              {{ isEn ? 'WASM vs JS latency (372 polygons)' : 'Latensi WASM vs JS (372 poligon)' }}
            </figcaption>
            <span class="font-mono-num text-[11px] text-[#64748b]">Node v22</span>
          </div>
          <p class="mt-1 text-[12.5px] leading-snug text-[#64748b]">
            {{ isEn ? 'Median of 15 runs. Hit parity is 100% across all sizes.' : 'Median 15 kali uji. Paritas hit 100% di semua ukuran.' }}
          </p>

          <div class="mt-5 space-y-3">
            <div v-for="b in nodeBaseline" :key="b.label">
              <div class="mb-1 flex justify-between font-mono-num text-[11.5px] text-[#334155]">
                <span class="font-medium text-[#0f172a]">{{ b.label }}</span>
                <span>{{ b.wasm.toFixed(2) }} / {{ b.js.toFixed(2) }} ms</span>
              </div>
              <div class="space-y-1">
                <div class="h-1.5 w-full bg-[#f1f5f9]">
                  <div class="bar-grow h-full bg-[#0f172a]" :style="{ width: `${Math.max((b.wasm / 20) * 100, 2)}%` }" />
                </div>
                <div class="h-1.5 w-full bg-[#f1f5f9]">
                  <div class="bar-grow h-full bg-[#94a3b8]" :style="{ width: `${Math.max((b.js / 20) * 100, 2)}%` }" />
                </div>
              </div>
            </div>
          </div>

          <div class="mt-2 flex justify-between border-t border-[#e5e7eb] pt-1 font-mono-num text-[10px] text-[#94a3b8]">
            <span>0 ms</span>
            <span>5</span>
            <span>10</span>
            <span>15</span>
            <span>20 ms</span>
          </div>
          <div class="mt-3 flex items-center justify-between text-[11.5px] text-[#64748b]">
            <span class="flex items-center gap-3">
              <span class="inline-flex items-center gap-1.5"><span class="h-2 w-2.5 bg-[#0f172a]" /> Rust WASM</span>
              <span class="inline-flex items-center gap-1.5"><span class="h-2 w-2.5 bg-[#94a3b8]" /> Pure JS</span>
            </span>
          </div>
          <p class="mt-2 text-[12px] leading-relaxed text-[#475569]">
            {{ isEn ? 'Single-point lookup averages 0.014 ms, well under the 10 ms UI budget.' : 'Rata-rata 1 klik titik hanya 0,014 ms, jauh di bawah batas 10 ms.' }}
          </p>
        </figure>

        <!-- 2. Confusion Matrix (clean scientific framing) -->
        <figure class="flex flex-col border-t border-[#e5e7eb] pt-6 lg:border-l lg:border-t-0 lg:pl-8 lg:pt-0">
          <div class="flex items-baseline justify-between gap-2">
            <figcaption class="text-[14.5px] font-semibold text-[#0f172a]">
              {{ isEn ? 'Spatial accuracy matrix' : 'Matriks akurasi lapangan' }}
            </figcaption>
            <span class="text-[11px] font-medium text-[#64748b]">{{ isEn ? 'Future Work' : 'Saran Lanjutan' }}</span>
          </div>
          <p class="mt-1 text-[12.5px] leading-snug text-[#64748b]">
            {{ isEn ? 'Planned stratified sampling (≥50 pts/class). Target OA ≥85%, Kappa ≥0.80.' : 'Rancangan uji lapangan ≥50 titik/kelas. Target OA ≥85%, Kappa ≥0,80.' }}
          </p>

          <table class="mt-5 w-full border-collapse border-y border-[#0f172a] text-center font-mono-num text-[12px]">
            <thead>
              <tr class="border-b border-[#cbd5e1] text-[#64748b]">
                <th class="py-1.5 text-[10.5px] font-medium">{{ isEn ? 'Field \\ Map' : 'Asli \\ Peta' }}</th>
                <th class="py-1.5 font-semibold text-[#11573b]">Z1</th>
                <th class="py-1.5 font-semibold text-[#7a5200]">Z2</th>
                <th class="py-1.5 font-semibold text-[#84231d]">Z3</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e5e7eb]">
              <tr>
                <td class="py-2 font-semibold text-[#11573b]">Z1</td>
                <td class="bg-[#eef6f2] py-2 font-semibold text-[#11573b]">n₁₁</td>
                <td class="py-2 text-[#cbd5e1]">·</td>
                <td class="py-2 text-[#cbd5e1]">·</td>
              </tr>
              <tr>
                <td class="py-2 font-semibold text-[#7a5200]">Z2</td>
                <td class="py-2 text-[#cbd5e1]">·</td>
                <td class="bg-[#fdf6e7] py-2 font-semibold text-[#7a5200]">n₂₂</td>
                <td class="py-2 text-[#cbd5e1]">·</td>
              </tr>
              <tr>
                <td class="py-2 font-semibold text-[#84231d]">Z3</td>
                <td class="py-2 text-[#cbd5e1]">·</td>
                <td class="py-2 text-[#cbd5e1]">·</td>
                <td class="bg-[#fbeee9] py-2 font-semibold text-[#84231d]">n₃₃</td>
              </tr>
            </tbody>
          </table>
          <p class="mt-3 text-[12px] leading-relaxed text-[#475569]">
            {{
              isEn
                ? 'Shaded diagonal cells count points where the map matches actual field conditions (no fabricated data).'
                : 'Kotak diagonal berwarna mencatat titik saat peta cocok dengan kondisi asli di lapangan (tanpa angka fiktif).'
            }}
          </p>
        </figure>

        <!-- 3. SUS Usability Gauge (clear scientific scale bands) -->
        <figure class="flex flex-col border-t border-[#e5e7eb] pt-6 lg:border-l lg:border-t-0 lg:pl-8 lg:pt-0">
          <div class="flex items-baseline justify-between gap-2">
            <figcaption class="text-[14.5px] font-semibold text-[#0f172a]">
              {{ isEn ? 'Usability scale (SUS)' : 'Skala ketergunaan (SUS)' }}
            </figcaption>
            <span class="text-[11px] font-medium text-[#64748b]">{{ isEn ? 'Future Work' : 'Saran Lanjutan' }}</span>
          </div>
          <p class="mt-1 text-[12.5px] leading-snug text-[#64748b]">
            {{ isEn ? '10 Likert items for 15–30 village officials, planners & residents.' : '10 butir kuesioner Likert bagi 15–30 aparat desa, perencana & warga.' }}
          </p>

          <div class="mt-8">
            <div class="mb-1 flex justify-between text-[10px] font-medium text-[#64748b]">
              <span>{{ isEn ? 'Poor' : 'Kurang' }}</span>
              <span class="pl-6">{{ isEn ? 'OK' : 'Cukup' }}</span>
              <span>{{ isEn ? 'Good' : 'Baik' }}</span>
              <span>{{ isEn ? 'Excellent' : 'Sangat Baik' }}</span>
            </div>
            <div class="relative flex h-3.5 w-full overflow-hidden bg-[#f1f5f9]">
              <div class="w-[50%] bg-[#f5d5d2]" />
              <div class="w-[18%] bg-[#f6e3b4]" />
              <div class="w-[17%] bg-[#cfe6da]" />
              <div class="w-[15%] bg-[#8bc4a8]" />
              <div class="absolute bottom-[-3px] top-[-3px] left-[68%] w-[2px] bg-[#0f172a]" title="SUS 68" />
              <div class="absolute bottom-[-3px] top-[-3px] left-[75%] w-[2px] bg-[#1d4ed8]" title="SUS 75" />
            </div>
            <div class="mt-2 flex justify-between font-mono-num text-[10.5px] text-[#64748b]">
              <span>0</span>
              <span class="pl-4">50</span>
              <span class="font-semibold text-[#0f172a]">68</span>
              <span class="font-semibold text-[#1d4ed8]">75</span>
              <span>100</span>
            </div>
          </div>

          <p class="mt-5 text-[12px] leading-relaxed text-[#475569]">
            {{
              isEn
                ? 'A score of 68 marks the standard acceptable threshold; 75 or higher indicates strong ease of use for non-GIS users.'
                : 'Skor 68 adalah batas layak pakai internasional; 75 ke atas menandakan aplikasi mudah dipahami oleh pengguna awam.'
            }}
          </p>
        </figure>
      </div>

      <!-- Black-Box Testing Table (Economist hairline style) -->
      <p class="mb-2 text-[11.5px] text-[#64748b] md:hidden">
        {{ isEn ? 'Swipe table horizontally →' : 'Geser tabel ke samping →' }}
      </p>
      <div class="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
        <table class="w-full min-w-[640px] border-collapse border-y border-[#0f172a] text-left text-[13.5px]">
          <thead class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
            <tr>
              <th class="py-2.5 pr-4">{{ isEn ? 'Req.' : 'Kode' }}</th>
              <th class="py-2.5 pr-4">{{ isEn ? 'Functional scenario (Black-Box)' : 'Skenario fungsional (Black-Box)' }}</th>
              <th class="py-2.5 pr-4">{{ isEn ? 'Verification note' : 'Catatan verifikasi' }}</th>
              <th class="py-2.5 text-right">{{ isEn ? 'Status' : 'Status' }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-[#e5e7eb]">
            <tr v-for="r in blackBoxRows" :key="r.code" class="transition-colors hover:bg-[#f4f4f2]/60">
              <td class="whitespace-nowrap py-2.5 pr-4 font-mono-num text-[12.5px] font-semibold text-[#0f172a]">{{ r.code }}</td>
              <td class="py-2.5 pr-4 text-[#0f172a]">{{ r.feature }}</td>
              <td class="py-2.5 pr-4 text-[#64748b]">{{ r.result }}</td>
              <td
                class="py-2.5 text-right whitespace-nowrap text-[12.5px] font-semibold"
                :class="r.status === 'ok' ? 'text-[#166534]' : 'text-[#92400e]'"
              >
                {{ r.status === 'ok' ? (isEn ? 'Valid' : 'Valid') : isEn ? 'Manual' : 'Cek Manual' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 3. Tech Stack with Real Official Logos -->
    <div class="mt-14">
      <h2 class="mb-4 text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
        {{ isEn ? 'Technology stack & architecture' : 'Tech stack & arsitektur sistem' }}
      </h2>
      <div class="space-y-6">
        <div v-for="group in stackGroups" :key="group.title">
          <p class="mb-2.5 text-[12.5px] font-medium text-[#64748b]">{{ group.title }}</p>
          <div class="grid grid-cols-2 gap-x-6 gap-y-4 border-t border-[#e5e7eb] pt-3.5 sm:grid-cols-3 lg:grid-cols-5">
            <div
              v-for="item in group.items"
              :key="item.name"
              class="flex items-center gap-3 py-1"
            >
              <img
                :src="item.icon"
                :alt="item.name"
                width="26"
                height="26"
                class="h-6.5 w-6.5 shrink-0 object-contain"
              />
              <div class="min-w-0">
                <p class="truncate text-[13.5px] font-medium text-[#0f172a]">{{ item.name }}</p>
                <p class="truncate text-[11.5px] text-[#64748b]">{{ item.role }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    </div>
  </article>
</template>

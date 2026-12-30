<script setup lang="ts">
import { computed } from 'vue';
import type { SummaryDocument } from '../types/spatial';
import { useI18n } from '../composables/useI18n';

defineProps<{
  summary: SummaryDocument | null;
}>();

const { isEn, t } = useI18n();

const steps = computed(() =>
  isEn.value
    ? [
        {
          num: '01',
          title: 'Collect open spatial data',
          desc: 'Official 26-village boundaries (Kemendagri), elevation (Terrarium DEM, ~38 m), 7,506 OSM buildings, roads, rivers, and 10-year ERA5 rainfall.',
        },
        {
          num: '02',
          title: 'Measure settlement patterns and terrain',
          desc: 'Compute slope steepness, road and river distance bands, building clustering (NNA with a 500 m edge buffer), and an eight-parameter carrying-capacity score (1 to 5).',
        },
        {
          num: '03',
          title: 'Apply safety rules and classify three zones',
          desc: 'Override scores where hard limits exist (slope above 40%, river setback under 80 m, flood-prone elevation under 6 m) to generate 372 clean control polygons.',
        },
        {
          num: '04',
          title: 'Run instant checks in the browser',
          desc: 'Click any point on the map or enter GPS coordinates. Lookup runs client-side in milliseconds via Rust WebAssembly, with a pure JavaScript fallback.',
        },
      ]
    : [
        {
          num: '01',
          title: 'Kumpulkan data peta terbuka',
          desc: 'Batas resmi 26 desa (Kemendagri), elevasi (Terrarium DEM, ~38 m), 7.506 bangunan OSM, jaringan jalan, sungai, serta curah hujan ERA5 2015–2024.',
        },
        {
          num: '02',
          title: 'Ukur pola rumah dan kondisi fisik lahan',
          desc: 'Hitung kemiringan lereng, jarak bangunan ke jalan dan sungai, pola mengelompok (NNA dengan buffer 500 m), serta skor daya dukung 8 parameter (skala 1 sampai 5).',
        },
        {
          num: '03',
          title: 'Terapkan batas aman dan bagi 3 zona',
          desc: 'Tandai kendala mutlak (lereng >40%, sempadan sungai <80 m, elevasi rawan banjir <6 m) untuk membentuk 372 poligon zona pengendalian.',
        },
        {
          num: '04',
          title: 'Periksa lokasi langsung di browser',
          desc: 'Klik titik di peta atau masukkan koordinat GPS. Pencarian zona diproses langsung di perangkat pengguna lewat Rust WebAssembly (atau JavaScript fallback).',
        },
      ],
);

const sklWeights = computed(() =>
  isEn.value
    ? [
        { param: 'Slope', weight: 20, proxy: false, source: 'Terrarium DEM (~38 m, AWS Open Data)', note: 'Hard limit above 40%' },
        { param: 'Landslide & flood hazard', weight: 20, proxy: true, source: 'DEM slope and river distance proxy', note: 'Pending BPBD / InaRISK map' },
        { param: 'Slope stability / foundation', weight: 15, proxy: true, source: 'DEM slope stability tiers', note: 'Pending ESDM geology map' },
        { param: 'Elevation / groundwater (TBE)', weight: 10, proxy: true, source: 'DEM elevation bands (12 to 150 m opt.)', note: 'Hydrological carrying capacity' },
        { param: 'Soil sensitivity', weight: 10, proxy: true, source: 'Slope and rainfall proxy', note: 'Pending BBSDLP soil map' },
        { param: 'Drainage', weight: 10, proxy: true, source: 'DEM TPI concavity proxy', note: 'Detects low basins prone to pooling' },
        { param: 'Land use / built-up cover', weight: 10, proxy: false, source: 'OSM buildings (7,506) & roads (822)', note: 'Reflects existing footprint' },
        { param: 'Annual rainfall', weight: 5, proxy: false, source: 'Open-Meteo ERA5 (2015–2024)', note: '5 stations (2,718 to 3,430 mm/yr)' },
      ]
    : [
        { param: 'Kelerengan', weight: 20, proxy: false, source: 'Terrarium DEM (~38 m, AWS Open Data)', note: 'Pembatas mutlak di atas 40%' },
        { param: 'Rawan longsor & banjir', weight: 20, proxy: true, source: 'Proksi lereng DEM & jarak sungai OSM', note: 'Menunggu peta BPBD / InaRISK' },
        { param: 'Kestabilan lereng / fondasi', weight: 15, proxy: true, source: 'Proksi kelas kelerengan DEM', note: 'Menunggu peta geologi ESDM' },
        { param: 'Ketinggian / muka air (TBE)', weight: 10, proxy: true, source: 'Proksi pita elevasi DEM (12–150 m)', note: 'Daya dukung hidrologis' },
        { param: 'Jenis & kepekaan tanah', weight: 10, proxy: true, source: 'Proksi lereng dan curah hujan', note: 'Menunggu peta tanah BBSDLP' },
        { param: 'Drainase', weight: 10, proxy: true, source: 'Proksi cekungan TPI DEM', note: 'Mendeteksi potensi genangan' },
        { param: 'Penggunaan lahan', weight: 10, proxy: false, source: 'Bangunan (7.506) & jalan OSM (822)', note: 'Mencerminkan lahan terbangun' },
        { param: 'Curah hujan tahunan', weight: 5, proxy: false, source: 'Open-Meteo ERA5 (2015–2024)', note: '5 stasiun (2.718–3.430 mm/th)' },
      ],
);

const matrixRows = computed(() =>
  isEn.value
    ? [
        {
          tier: 'Permitted / Encouraged',
          plain: 'Generally safe for housing with standard permits.',
          share: '22.1%',
          area: '10,380.2 ha',
          pp21: 'Encouraged Zone',
          criteria: 'High SKL, no hard constraint, aligned with plan.',
          instruments: 'Standard KKPR approval, basic utility incentives, RDTR/RTRW intensity.',
          dot: 'bg-[#1e6b4a]',
        },
        {
          tier: 'Restricted',
          plain: 'Allowed with engineering and drainage conditions.',
          share: '12.1%',
          area: '5,710.5 ha',
          pp21: 'Moderate Control Zone',
          criteria: 'Moderate SKL or conditional/non-aligned without protected-area conflict.',
          instruments: 'Conditional KKPR (geotechnical & drainage study), KDB/KLB caps, <200 units/ha.',
          dot: 'bg-[#b27b09]',
        },
        {
          tier: 'Strictly Controlled',
          plain: 'Avoid for new residential construction.',
          share: '65.8%',
          area: '30,922.9 ha',
          pp21: 'Strict Control Zone',
          criteria: 'Slope >40%, river setback <80 m, flood-prone <6 m, or low SKL.',
          instruments: 'Restrict or deny new housing KKPR, disincentives, PP 21/2021 sanctions, mitigation.',
          dot: 'bg-[#a9322a]',
        },
      ]
    : [
        {
          tier: 'Dapat Dilanjutkan',
          plain: 'Umumnya aman dibangun dengan izin standar.',
          share: '22,1%',
          area: '10.380,2 ha',
          pp21: 'Zona yang Didorong',
          criteria: 'SKL Tinggi, tanpa kendala mutlak, selaras dengan rencana ruang.',
          instruments: 'KKPR sesuai peruntukan, insentif PSU dasar, intensitas mengikuti RDTR/RTRW.',
          dot: 'bg-[#1e6b4a]',
        },
        {
          tier: 'Dibatasi',
          plain: 'Boleh dibangun dengan syarat kajian teknis.',
          share: '12,1%',
          area: '5.710,5 ha',
          pp21: 'Zona Kendali Sedang',
          criteria: 'SKL Sedang atau bersyarat/tidak selaras tanpa konflik lindung.',
          instruments: 'KKPR bersyarat (geoteknik & drainase), batas KDB/KLB, kepadatan <200 unit/ha.',
          dot: 'bg-[#b27b09]',
        },
        {
          tier: 'Dikendalikan Ketat',
          plain: 'Sebaiknya dihindari untuk hunian baru.',
          share: '65,8%',
          area: '30.922,9 ha',
          pp21: 'Zona Kendali Ketat',
          criteria: 'Lereng >40%, sempadan sungai <80 m, elevasi rawan banjir <6 m, atau SKL Rendah.',
          instruments: 'Pembatasan/penolakan KKPR hunian baru, disinsentif, sanksi PP 21/2021, mitigasi.',
          dot: 'bg-[#a9322a]',
        },
      ],
);

const completedMethods = computed(() =>
  isEn.value
    ? [
        { name: 'Official 26-village borders & RDTR/RTRW split', detail: '47,013.8 ha (12 RDTR = 7,322.6 ha; 14 RTRW = 39,691.2 ha)' },
        { name: 'NNA + Z-score (500 m buffer), Multi-Ring Buffer, KLT/KB', detail: '20 clustered, 1 random (Labuan Uki), 5 unmapped in OSM; 98.56% within 100 m of roads' },
        { name: '8-parameter SKL overlay & 3-tier PP 21/2021 zones', detail: '372 polygons (Z1 22.1%, Z2 12.1%, Z3 65.8%; 0.2 ha rounding difference)' },
        { name: 'Cross-check vs Pilomonu et al. (2021)', detail: '65.8% Z3 (30,922.9 ha) matches ~66% very low capability (31,080.7 ha)' },
        { name: 'Rust unit tests & production build', detail: 'cargo test 2/2 passed (0.01 s); vue-tsc + vite build 0 errors' },
        { name: 'WASM vs JS benchmark & hit parity (372 polygons)', detail: '100% hit match (62, 605, 3,079, 6,057); 0.0138 ms single-query avg (Node v22.22.2)' },
      ]
    : [
        { name: 'Batas resmi 26 desa & pembagian RDTR/RTRW', detail: '47.013,8 ha (12 RDTR = 7.322,6 ha; 14 RTRW = 39.691,2 ha)' },
        { name: 'NNA + Uji Z (buffer 500 m), Multi-Ring Buffer, KLT/KB', detail: '20 mengelompok, 1 acak (Labuan Uki), 5 kosong di OSM; 98,56% <100 m dari jalan' },
        { name: 'Overlay 8 parameter SKL & 3 zona PP 21/2021', detail: '372 poligon (Z1 22,1%, Z2 12,1%, Z3 65,8%; selisih pembulatan 0,2 ha)' },
        { name: 'Crosscheck vs Pilomonu et al. (2021)', detail: '65,8% Z3 (30.922,9 ha) selaras dengan ~66% daya dukung sangat rendah (31.080,7 ha)' },
        { name: 'Unit test Rust & build produksi TypeScript', detail: 'cargo test 2/2 lulus (0,01 dtk); vue-tsc + vite build 0 error' },
        { name: 'Benchmark & paritas hit WASM vs JS (372 poligon)', detail: 'Paritas 100% (62, 605, 3.079, 6.057); rata-rata 0,0138 ms/kueri tunggal (Node v22.22.2)' },
      ],
);

const regulations = computed(() =>
  isEn.value
    ? [
        'Law (UU) No. 26 of 2007 on Spatial Planning',
        'Law (UU) No. 1 of 2011 on Housing and Settlement Areas (RP3KP mandate)',
        'Government Regulation (PP) No. 21 of 2021 on Spatial Planning Implementation',
        'Ministry of PUPR Regulation No. 02/PRT/M/2016 (200 units/ha density threshold)',
        'Bolaang Mongondow Regional Reg. (Perda) No. 2 of 2014: RTRW 2014–2034 (14 villages)',
        'Bolaang Mongondow Regent Reg. (Perbup) No. 26 of 2021: RDTR Lolak Urban Area 2021–2041 (12 villages)',
      ]
    : [
        'UU No. 26 Tahun 2007 tentang Penataan Ruang',
        'UU No. 1 Tahun 2011 tentang Perumahan dan Kawasan Permukiman (amanat RP3KP)',
        'PP No. 21 Tahun 2021 tentang Penyelenggaraan Penataan Ruang',
        'Permen PUPR No. 02/PRT/M/2016 (ambang kepadatan bangunan 200 unit/ha)',
        'Perda Kab. Bolaang Mongondow No. 2 Tahun 2014 tentang RTRW 2014–2034 (14 desa)',
        'Perbup Kab. Bolaang Mongondow No. 26 Tahun 2021 tentang RDTR Kawasan Perkotaan Lolak 2021–2041 (12 desa)',
      ],
);
</script>

<template>
  <article class="mx-auto max-w-[1280px] px-4 py-7 sm:px-6 sm:py-10 lg:px-8">
    <!-- Editorial Page Header -->
    <header class="border-b border-[#0f172a] pb-6 sm:pb-7">
      <h1 class="text-[26px] font-semibold leading-[1.14] tracking-[-0.03em] text-[#0f172a] sm:text-[38px]" style="text-wrap: balance">
        {{ t.methodology.title }}
      </h1>
      <p class="mt-2.5 max-w-[64ch] text-[14.5px] leading-[1.6] text-[#475569] sm:mt-3 sm:text-[15.5px]" style="text-wrap: pretty">
        {{ t.methodology.subtitle }}
      </p>
    </header>

    <div class="mt-12 space-y-14">
      <!-- 1. Plain-language Workflow (Editorial numbered list, zero card boxes) -->
      <section>
        <div class="mb-5">
          <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
            {{ isEn ? 'How this analysis works' : 'Alur kerja analisis' }}
          </h2>
          <p class="mt-1 max-w-[60ch] text-[14px] text-[#64748b]">
            {{
              isEn
                ? 'Four steps turning raw satellite and map data into an instant site-suitability readout.'
                : 'Empat tahap dari data peta dan satelit hingga menjadi status lokasi siap pakai.'
            }}
          </p>
        </div>

        <ol class="divide-y divide-[#e5e7eb] border-y border-[#e5e7eb]">
          <li
            v-for="step in steps"
            :key="step.num"
            class="grid gap-1.5 py-4 sm:grid-cols-[56px_220px_1fr] sm:items-baseline sm:gap-4"
          >
            <span class="font-mono-num text-[14px] font-medium text-[#94a3b8]">{{ step.num }}</span>
            <h3 class="text-[14.5px] font-semibold text-[#0f172a]">{{ step.title }}</h3>
            <p class="text-[14px] leading-[1.55] text-[#475569]">{{ step.desc }}</p>
          </li>
        </ol>
      </section>

      <!-- 2. Reading the Three Settlement Metrics (Asymmetric journal rows, monochrome SVG) -->
      <section>
        <div class="mb-5">
          <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
            {{ isEn ? 'Reading the three settlement metrics' : 'Cara membaca 3 metrik permukiman' }}
          </h2>
          <p class="mt-1 max-w-[60ch] text-[14px] text-[#64748b]">
            {{
              isEn
                ? 'Plain definitions paired with the measured figures for Lolak District.'
                : 'Definisi singkat beserta angka hasil pengukuran langsung di Kecamatan Lolak.'
            }}
          </p>
        </div>

        <div class="divide-y divide-[#e5e7eb] border-y border-[#e5e7eb]">
          <!-- NNA -->
          <div class="grid gap-4 py-5 sm:grid-cols-[120px_1fr_132px] sm:items-center">
            <svg viewBox="0 0 112 36" class="h-9 w-[112px]" aria-hidden="true">
              <rect x="0.5" y="0.5" width="32" height="35" fill="none" stroke="#cbd5e1" />
              <circle cx="11" cy="14" r="1.9" fill="#0f172a" />
              <circle cx="16" cy="12" r="1.9" fill="#0f172a" />
              <circle cx="13.5" cy="19" r="1.9" fill="#0f172a" />
              <circle cx="20.5" cy="16.5" r="1.9" fill="#0f172a" />
              <circle cx="17.5" cy="22.5" r="1.9" fill="#0f172a" />

              <rect x="39.5" y="0.5" width="32" height="35" fill="none" stroke="#cbd5e1" />
              <circle cx="46" cy="10" r="1.6" fill="#64748b" />
              <circle cx="63" cy="13" r="1.6" fill="#64748b" />
              <circle cx="51" cy="26" r="1.6" fill="#64748b" />
              <circle cx="64" cy="27" r="1.6" fill="#64748b" />
              <circle cx="55" cy="18" r="1.6" fill="#64748b" />

              <rect x="78.5" y="0.5" width="32" height="35" fill="none" stroke="#cbd5e1" />
              <circle cx="86" cy="9" r="1.5" fill="#94a3b8" />
              <circle cx="103" cy="9" r="1.5" fill="#94a3b8" />
              <circle cx="94.5" cy="18" r="1.5" fill="#94a3b8" />
              <circle cx="86" cy="27" r="1.5" fill="#94a3b8" />
              <circle cx="103" cy="27" r="1.5" fill="#94a3b8" />
            </svg>
            <div>
              <h3 class="text-[14.5px] font-semibold text-[#0f172a]">
                {{ isEn ? 'Nearest Neighbor Analysis (NNA) & Z-score' : 'Pola sebaran bangunan (NNA & Uji Z)' }}
              </h3>
              <p class="mt-1 text-[13.5px] leading-[1.55] text-[#475569]">
                {{
                  isEn
                    ? 'Tests whether houses sit clustered together, randomly, or evenly spaced. A 500 m search buffer prevents distortion at village borders.'
                    : 'Mengukur apakah rumah warga cenderung berkumpul, acak, atau berjauhan merata. Buffer 500 m dipakai agar perhitungan di tepi desa tidak bias.'
                }}
              </p>
            </div>
            <div class="sm:text-right">
              <p class="font-mono-num text-[22px] font-semibold leading-none tracking-[-0.02em] text-[#0f172a]">20 / 21</p>
              <p class="mt-1 text-[12px] text-[#64748b]">{{ isEn ? 'villages clustered' : 'desa mengelompok' }}</p>
            </div>
          </div>

          <!-- Multi-Ring Buffer -->
          <div class="grid gap-4 py-5 sm:grid-cols-[120px_1fr_132px] sm:items-center">
            <svg viewBox="0 0 112 36" class="h-9 w-[112px]" aria-hidden="true">
              <circle cx="56" cy="18" r="16.5" fill="none" stroke="#cbd5e1" stroke-dasharray="2 2" />
              <circle cx="56" cy="18" r="11" fill="none" stroke="#94a3b8" />
              <circle cx="56" cy="18" r="5.5" fill="none" stroke="#0f172a" stroke-width="1.2" />
              <line x1="10" y1="18" x2="102" y2="18" stroke="#0f172a" stroke-width="1.5" />
            </svg>
            <div>
              <h3 class="text-[14.5px] font-semibold text-[#0f172a]">
                {{ isEn ? 'Multi-Ring Buffer' : 'Jarak ke jalan & sungai (Multi-Ring Buffer)' }}
              </h3>
              <p class="mt-1 text-[13.5px] leading-[1.55] text-[#475569]">
                {{
                  isEn
                    ? 'Groups mapped buildings into four distance bands (0–100 m, 100–250 m, 250–500 m, >500 m) to measure road dependence and stream exposure.'
                    : 'Mengelompokkan bangunan ke 4 kelas jarak (0–100 m, 100–250 m, 250–500 m, >500 m) untuk melihat ketergantungan pada jalan dan kedekatan ke sungai.'
                }}
              </p>
            </div>
            <div class="sm:text-right">
              <p class="font-mono-num text-[22px] font-semibold leading-none tracking-[-0.02em] text-[#0f172a]">98.56%</p>
              <p class="mt-1 text-[12px] text-[#64748b]">{{ isEn ? 'within 100 m of roads' : '<100 m dari jalan' }}</p>
            </div>
          </div>

          <!-- KLT & KB -->
          <div class="grid gap-4 py-5 sm:grid-cols-[120px_1fr_132px] sm:items-center">
            <svg viewBox="0 0 112 36" class="h-9 w-[112px]" aria-hidden="true">
              <rect x="16" y="4" width="80" height="28" fill="none" stroke="#cbd5e1" />
              <rect x="24" y="10" width="11" height="8" fill="#0f172a" />
              <rect x="39" y="10" width="9" height="8" fill="#0f172a" />
              <rect x="28" y="21" width="12" height="6" fill="#475569" />
              <rect x="55" y="12" width="14" height="10" fill="#94a3b8" />
              <rect x="74" y="14" width="12" height="8" fill="#cbd5e1" />
            </svg>
            <div>
              <h3 class="text-[14.5px] font-semibold text-[#0f172a]">
                {{ isEn ? 'Building coverage (KLT) & density (KB)' : 'Kepadatan bangunan (KLT & KB)' }}
              </h3>
              <p class="mt-1 text-[13.5px] leading-[1.55] text-[#475569]">
                {{
                  isEn
                    ? 'KLT estimates rooftop area (110 m² assumed per building). KB counts buildings per hectare against the 200 units/ha threshold (PUPR 02/2016).'
                    : 'KLT memperkirakan persen lahan tertutup atap (asumsi 110 m² per bangunan OSM). KB menghitung jumlah rumah per hektare terhadap batas 200 unit/ha.'
                }}
              </p>
            </div>
            <div class="sm:text-right">
              <p class="font-mono-num text-[22px] font-semibold leading-none tracking-[-0.02em] text-[#0f172a]">4.01</p>
              <p class="mt-1 text-[12px] text-[#64748b]">{{ isEn ? 'max units/ha (Motabang)' : 'tertinggi u/ha (Motabang)' }}</p>
            </div>
          </div>
        </div>
      </section>

      <!-- 3. SKL Weights with integrated single-hue horizontal bars (NO rainbow bar, NO duplicate) -->
      <section>
        <div class="mb-4">
          <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
            {{ isEn ? 'Eight land-capability (SKL) parameters' : 'Bobot 8 parameter kelayakan lahan (SKL)' }}
          </h2>
          <p class="mt-1 max-w-[64ch] text-[14px] text-[#64748b]">
            {{
              isEn
                ? 'Each factor is scored from 1 (least suitable) to 5 (most suitable), then combined using the weights below (total 100%).'
                : 'Setiap faktor diberi skor 1 (kurang sesuai) sampai 5 (sangat sesuai), lalu dijumlahkan sesuai bobot di bawah (total 100%).'
            }}
          </p>
        </div>

        <p class="mb-2 text-[11.5px] text-[#64748b] md:hidden">
          {{ isEn ? 'Swipe table horizontally →' : 'Geser tabel ke samping →' }}
        </p>
        <div class="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
          <table class="w-full min-w-[640px] border-collapse border-y border-[#0f172a] text-left text-[13.5px]">
            <thead>
              <tr class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
                <th class="py-2.5 pr-4">{{ t.methodology.colParam }}</th>
                <th class="w-[155px] py-2.5 pr-4">{{ t.methodology.colWeight }}</th>
                <th class="py-2.5 pr-4">{{ t.methodology.colSource }}</th>
                <th class="py-2.5">{{ t.methodology.colNote }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e5e7eb]">
              <tr v-for="row in sklWeights" :key="row.param">
                <td class="py-2.5 pr-4 font-medium text-[#0f172a]">
                  {{ row.param }}<span v-if="row.proxy" class="ml-0.5 text-[#64748b]">*</span>
                </td>
                <td class="py-2.5 pr-4">
                  <div class="flex items-center gap-2.5">
                    <div class="h-1.5 w-20 overflow-hidden bg-[#f1f5f9]">
                      <div class="h-full bg-[#0f172a]" :style="{ width: `${row.weight * 5}%` }" />
                    </div>
                    <span class="font-mono-num text-[13px] font-medium text-[#0f172a]">{{ row.weight }}%</span>
                  </div>
                </td>
                <td class="py-2.5 pr-4 text-[#475569]">{{ row.source }}</td>
                <td class="py-2.5 text-[#64748b]">{{ row.note }}</td>
              </tr>
              <tr class="border-t border-[#0f172a] font-semibold">
                <td class="py-2.5 pr-4 text-[#0f172a]">{{ t.methodology.totalLabel }}</td>
                <td class="py-2.5 pr-4 font-mono-num text-[#0f172a]">100%</td>
                <td colspan="2" class="py-2.5 text-[12.5px] font-normal text-[#64748b]">
                  {{
                    isEn
                      ? '*Proxy from DEM and hydrology until official BPBD, ESDM, and BBSDLP shapefiles are acquired. Local script: scripts/run_spatial_analysis_local.py.'
                      : '*Masih memakai proksi fisik DEM dan hidrologi sampai berkas resmi BPBD, ESDM, dan BBSDLP tersedia. Skrip: scripts/run_spatial_analysis_local.py.'
                  }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- 4. Unified 3-Zone Meaning & Decision Matrix (NO duplicate 3-column dot row) -->
      <section>
        <div class="mb-4">
          <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
            {{ isEn ? 'What the three zones mean (Table 3.4 & PP 21/2021)' : 'Arti 3 zona warna & matriks keputusan (Tabel 3.4)' }}
          </h2>
          <p class="mt-1 max-w-[64ch] text-[14px] text-[#64748b]">
            {{
              isEn
                ? 'Combined plain-language guidance, measured share across Lolak District, and statutory policy instruments.'
                : 'Penjelasan sederhana bagi warga, porsi luas terukur di Kecamatan Lolak, serta instrumen resmi PP No. 21/2021.'
            }}
          </p>
        </div>

        <p class="mb-2 text-[11.5px] text-[#64748b] md:hidden">
          {{ isEn ? 'Swipe table horizontally →' : 'Geser tabel ke samping →' }}
        </p>
        <div class="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
          <table class="w-full min-w-[680px] border-collapse border-y border-[#0f172a] text-left text-[13.5px]">
            <thead>
              <tr class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
                <th class="py-2.5 pr-4">{{ isEn ? 'Zone & plain meaning' : 'Zona & arti sederhana' }}</th>
                <th class="py-2.5 pr-4 text-right whitespace-nowrap">{{ isEn ? 'Lolak share' : 'Luas Lolak' }}</th>
                <th class="py-2.5 pr-4">{{ isEn ? 'Trigger rule' : 'Kriteria' }}</th>
                <th class="py-2.5">{{ t.methodology.colInstrument }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e5e7eb]">
              <tr v-for="m in matrixRows" :key="m.tier">
                <td class="py-3.5 pr-4 align-top">
                  <p class="flex items-center gap-2 font-semibold text-[#0f172a] whitespace-nowrap">
                    <span class="inline-block h-2 w-2 rounded-full" :class="m.dot" />
                    {{ m.tier }}
                  </p>
                  <p class="mt-0.5 pl-4 text-[12.5px] text-[#475569]">{{ m.plain }}</p>
                  <p class="mt-0.5 pl-4 text-[12px] text-[#64748b]">{{ m.pp21 }}</p>
                </td>
                <td class="py-3.5 pr-4 text-right align-top whitespace-nowrap">
                  <p class="font-mono-num font-semibold text-[#0f172a]">{{ m.share }}</p>
                  <p class="mt-0.5 font-mono-num text-[12px] text-[#64748b]">{{ m.area }}</p>
                </td>
                <td class="py-3.5 pr-4 align-top text-[#475569]">{{ m.criteria }}</td>
                <td class="py-3.5 align-top text-[#334155]">{{ m.instruments }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- 5. Completed Methods & Verification Summary -->
      <section>
        <div class="mb-4">
          <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
            {{ isEn ? 'Completed methods & verification' : 'Metode & pengujian yang telah diselesaikan' }}
          </h2>
          <p class="mt-1 max-w-[64ch] text-[14px] text-[#64748b]">
            {{
              isEn
                ? 'Summary of analytical stages, spatial cross-checks, and engineering tests executed in this publication.'
                : 'Ringkasan tahapan analisis, verifikasi silang spasial, dan pengujian sistem yang sudah selesai pada penelitian ini.'
            }}
          </p>
        </div>

        <p class="mb-2 text-[11.5px] text-[#64748b] md:hidden">
          {{ isEn ? 'Swipe table horizontally →' : 'Geser tabel ke samping →' }}
        </p>
        <div class="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
          <table class="w-full min-w-[640px] border-collapse border-y border-[#0f172a] text-left text-[13.5px]">
            <thead>
              <tr class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
                <th class="py-2.5 pr-4">{{ isEn ? 'Method / test' : 'Metode / pengujian' }}</th>
                <th class="py-2.5 pr-4">{{ isEn ? 'Verified result' : 'Hasil terverifikasi' }}</th>
                <th class="py-2.5 text-right">{{ isEn ? 'Status' : 'Status' }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e5e7eb]">
              <tr v-for="item in completedMethods" :key="item.name">
                <td class="py-2.5 pr-4 font-medium text-[#0f172a]">{{ item.name }}</td>
                <td class="py-2.5 pr-4 text-[#475569]">{{ item.detail }}</td>
                <td class="py-2.5 text-right whitespace-nowrap text-[12.5px] font-semibold text-[#166534]">
                  {{ isEn ? 'Completed' : 'Selesai' }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="mt-3 text-[13px] text-[#64748b]">
          {{
            isEn
              ? 'Follow-up field validation and official agency integrations are detailed on the Future Work tab.'
              : 'Rekomendasi data resmi instansi dan validasi lapangan lanjutan dijelaskan lengkap pada tab Saran Lanjutan.'
          }}
        </p>
      </section>

      <!-- 6. Geodesy Note & Legal References (Clean 2-col split, no boxes) -->
      <section class="grid gap-10 border-t border-[#e5e7eb] pt-10 md:grid-cols-[1fr_1.25fr]">
        <div>
          <h2 class="text-[16px] font-semibold text-[#0f172a]">{{ t.methodology.geodesyTitle }}</h2>
          <p class="mt-2.5 text-[13.5px] leading-[1.65] text-[#475569]">
            {{ t.methodology.geodesyText1 }} <strong class="font-semibold text-[#0f172a]">{{ t.methodology.geodesyCoords }}</strong>
            {{ t.methodology.geodesyText2 }}
            <strong class="font-semibold text-[#0f172a]">EPSG:32651</strong>
            {{ t.methodology.geodesyText3 }}
            <span class="font-medium text-[#334155]">EPSG:32751</span>
            {{ t.methodology.geodesyText4 }}
            <strong class="font-semibold text-[#0f172a]">EPSG:4326</strong>
            {{ t.methodology.geodesyText5 }}
          </p>
        </div>

        <div>
          <h2 class="text-[16px] font-semibold text-[#0f172a]">{{ t.methodology.sec3Title }}</h2>
          <ol class="mt-2.5 divide-y divide-[#e5e7eb] border-t border-[#e5e7eb] text-[13.5px] text-[#334155]">
            <li v-for="(reg, i) in regulations" :key="reg" class="flex gap-3 py-2">
              <span class="font-mono-num text-[12px] text-[#94a3b8]">{{ String(i + 1).padStart(2, '0') }}</span>
              <span>{{ reg }}</span>
            </li>
          </ol>
        </div>
      </section>
    </div>
  </article>
</template>

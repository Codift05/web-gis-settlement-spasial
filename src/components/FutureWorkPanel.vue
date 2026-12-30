<script setup lang="ts">
import { computed } from 'vue';
import { useI18n } from '../composables/useI18n';

const { isEn } = useI18n();

const recommendations = computed(() =>
  isEn.value
    ? [
        {
          num: '01',
          priority: 'High',
          title: 'Replace proxy layers with official agency maps',
          current: 'Slope, elevation, TPI drainage, and river proximity proxies from Terrarium DEM & OSM.',
          target: 'Official BPBD / InaRISK hazard polygons, ESDM geological stability maps, and BBSDLP soil maps.',
          benefit: 'Moves carrying-capacity scoring from physical screening to agency-verified regulatory evidence.',
          how: 'Upload official shapefiles to the companion GEE / Colab scripts (EPSG:32651) and regenerate public/data/ with zero frontend edits.',
        },
        {
          num: '02',
          priority: 'High',
          title: 'Complete building footprints in rural villages',
          current: 'Five villages (Baturapa, Baturapa II, Buntalo Timur, Pinogaluman Timur, and Sauk) have 0 mapped OSM buildings; three more have fewer than 20.',
          target: 'Google Open Buildings v3 footprints (confidence ≥ 0.70) supplemented by local village verification.',
          benefit: 'Produces complete NNA clustering, Z-score, KLT, and KB coverage across all 26 villages without mapping gaps.',
          how: 'Run ggee-colab/01_gee_extract_lolak.js to export Open Buildings v3 centroids and re-run 02_colab_nna_skl_overlay.ipynb.',
        },
        {
          num: '03',
          priority: 'High',
          title: 'Field ground check and Confusion Matrix',
          current: 'Macro totals already align with Pilomonu et al. (2021) (65.8% Z3 vs ~66% low capability), but no site-level field accuracy score is recorded yet.',
          target: 'Stratified random sampling of at least 50 GPS points per control zone (≥ 150 points total) verified on site.',
          benefit: 'Yields publishable Overall Accuracy (target ≥ 85%), User’s/Producer’s Accuracy, and Cohen’s Kappa (target ≥ 0.80).',
          how: 'Collect coordinates with GPS in the field, record observed land condition, and run the Confusion Matrix block in the Colab notebook.',
        },
        {
          num: '04',
          priority: 'Medium',
          title: 'Usability survey (SUS) and mobile print check',
          current: 'Interactive UI, ID/EN switching, and @media print CSS are implemented; formal respondent scoring is reserved for follow-up evaluation.',
          target: '10-item System Usability Scale (SUS) survey with 15 to 30 village officials, planners, and residents, plus Android/iOS print checks (FR-08).',
          benefit: 'Confirms practical readiness for everyday municipal and village-office workflows (target SUS score ≥ 68).',
          how: 'Share the deployed link during village workshops, collect Likert responses, and verify Print / Save as PDF output on mobile browsers.',
        },
        {
          num: '05',
          priority: 'Medium',
          title: 'Spatial R-tree indexing for parcel-scale datasets',
          current: 'Linear AABB scan across 372 zone polygons gives 0.0138 ms single-query lookup and 100% hit parity with JavaScript.',
          target: 'Embed an rstar R-tree spatial index inside Rust WASM when expanding from village zoning to thousands of land-parcel polygons.',
          benefit: 'Turns O(n) polygon scanning into logarithmic lookup so client-side WebGIS scales smoothly across entire regencies.',
          how: 'Add the rstar crate in rust-spatial/Cargo.toml, build the tree once during load_geojson, and re-run the Benchmark tab.',
        },
      ]
    : [
        {
          num: '01',
          priority: 'Prioritas Tinggi',
          title: 'Integrasi peta resmi instansi daerah & nasional',
          current: 'Parameter bencana, fondasi, tanah, dan drainase saat ini memakai proksi fisik dari Terrarium DEM dan sungai OSM.',
          target: 'Peta resmi rawan bencana BPBD / InaRISK, geologi ESDM, serta peta jenis tanah BBSDLP.',
          benefit: 'Meningkatkan hasil dari penapisan awal berbasis data terbuka menjadi rujukan yang selaras penuh dengan dokumen resmi instansi.',
          how: 'Unggah shapefile resmi ke skrip pendamping GEE / Colab (EPSG:32651), lalu timpa file di public/data/ tanpa mengubah kode tampilan.',
        },
        {
          num: '02',
          priority: 'Prioritas Tinggi',
          title: 'Pelengkapan tapak bangunan di 5 desa pedalaman',
          current: 'Lima desa (Baturapa, Baturapa II, Buntalo Timur, Pinogaluman Timur, dan Sauk) belum memiliki bangunan di OSM; tiga desa lain di bawah 20 unit.',
          target: 'Tapak bangunan Google Open Buildings v3 (confidence ≥ 0,70) yang dipadukan dengan verifikasi desa.',
          benefit: 'Melengkapi nilai NNA, Uji Z, KLT, dan KB secara merata di seluruh 26 desa tanpa celah data.',
          how: 'Jalankan ggee-colab/01_gee_extract_lolak.js untuk mengekspor titik bangunan, lalu proses ulang di 02_colab_nna_skl_overlay.ipynb.',
        },
        {
          num: '03',
          priority: 'Prioritas Tinggi',
          title: 'Validasi lapangan (Ground Check & Confusion Matrix)',
          current: 'Proporsi makro sudah selaras dengan Pilomonu et al. (2021) (65,8% Z3 vs ~66% daya dukung sangat rendah), tetapi uji titik lapangan belum dilaksanakan.',
          target: 'Sampling acak berstrata minimal 50 titik GPS per kelas zona (total ≥ 150 titik) yang dicek langsung di lokasi.',
          benefit: 'Menghasilkan nilai Overall Accuracy (target ≥ 85%), akurasi per kelas, dan Koefisien Kappa (target ≥ 0,80) untuk standar jurnal.',
          how: 'Catat koordinat dan kondisi fisik aktual di lapangan, lalu hitung matriks akurasi di notebook Colab.',
        },
        {
          num: '04',
          priority: 'Prioritas Sedang',
          title: 'Survei ketergunaan (SUS) & uji cetak ponsel asli',
          current: 'Antarmuka interaktif, mode ID/EN, dan CSS cetak (@media print) sudah siap dipakai; penilaian responden formal belum dijalankan.',
          target: 'Kuesioner System Usability Scale (SUS) 10 butir kepada 15–30 responden aparat desa, perencana, dan warga serta uji cetak FR-08 di Android/iOS.',
          benefit: 'Membuktikan kemudahan penggunaan oleh masyarakat awam dan perangkat desa (target skor SUS ≥ 68).',
          how: 'Bagikan tautan WebGIS saat sosialisasi desa, kumpulkan skor Likert 1–5, dan cek hasil Simpan sebagai PDF di browser ponsel.',
        },
        {
          num: '05',
          priority: 'Prioritas Sedang',
          title: 'Indeks spasial R-tree di Rust WASM untuk skala persil',
          current: 'Pemindaian linear AABB pada 372 poligon sudah sangat cepat (0,0138 ms per klik) dengan paritas hit 100% terhadap JavaScript.',
          target: 'Menambahkan struktur indeks spasial rstar (R-tree) di dalam modul Rust WASM bila data berkembang menjadi ribuan poligon persil/bidang tanah.',
          benefit: 'Menjaga pencarian tetap instan pada cakupan satu kabupaten atau skala persil tanpa membebani browser.',
          how: 'Tambahkan crate rstar pada rust-spatial/Cargo.toml, bangun indeks saat load_geojson, lalu uji ulang di tab Benchmark.',
        },
      ],
);

const roadmapSummary = computed(() =>
  isEn.value
    ? [
        { phase: 'Short term', scope: 'Agency shapefiles & Open Buildings v3', output: 'Full 26-village attribution without proxies' },
        { phase: 'Mid term', scope: 'Field Ground Check (≥150 pts) & SUS (15–30 users)', output: 'Measured OA, Kappa & SUS scores for follow-up paper' },
        { phase: 'Long term', scope: 'R-tree indexing & parcel-scale KKPR data', output: 'Regency-wide operational planning tool' },
      ]
    : [
        { phase: 'Jangka pendek', scope: 'Peta resmi instansi & Open Buildings v3', output: 'Atribut lengkap 26 desa tanpa proksi' },
        { phase: 'Jangka menengah', scope: 'Ground Check (≥150 titik) & survei SUS (15–30 org)', output: 'Skor OA, Kappa & SUS terukur untuk studi lanjut' },
        { phase: 'Jangka panjang', scope: 'Indeks R-tree & data skala persil KKPR', output: 'Layanan perencanaan lintas kecamatan/kabupaten' },
      ],
);
</script>

<template>
  <article class="mx-auto max-w-[1280px] px-4 py-7 sm:px-6 sm:py-10 lg:px-8">
    <!-- Clean Editorial Header (matching Methodology & other tabs) -->
    <header class="border-b border-[#0f172a] pb-6 sm:pb-7">
      <h1 class="text-[26px] font-semibold leading-[1.14] tracking-[-0.03em] text-[#0f172a] sm:text-[38px]" style="text-wrap: balance">
        {{ isEn ? 'Recommendations for Future Research' : 'Saran Penelitian Lanjutan' }}
      </h1>
      <p class="mt-2.5 max-w-[72ch] text-left text-[14.5px] leading-[1.6] text-[#475569] sm:mt-3 sm:text-justify sm:text-[15.5px]">
        {{
          isEn
            ? 'This published study establishes a reproducible open-data and WebGIS baseline for all 26 villages in Lolak District. The five extensions below outline clear next steps for researchers, planners, and local agencies.'
            : 'Penelitian ini telah menghasilkan basis data terbuka dan WebGIS operasional yang siap dipublikasikan untuk 26 desa di Kecamatan Lolak. Lima poin di bawah ini merangkum langkah pengembangan bagi peneliti, perencana, maupun instansi daerah.'
        }}
      </p>
    </header>

    <div class="mt-12 space-y-14">
      <!-- Numbered Editorial Recommendations (Zero card soup) -->
      <section>
        <div class="divide-y divide-[#e5e7eb] border-b border-[#e5e7eb]">
          <div
            v-for="item in recommendations"
            :key="item.num"
            class="grid gap-4 py-7 lg:grid-cols-[56px_280px_1fr] lg:gap-8"
          >
            <div>
              <span class="font-mono-num text-[15px] font-medium text-[#94a3b8]">{{ item.num }}</span>
            </div>

            <div>
              <h2 class="text-[17px] font-semibold leading-snug tracking-[-0.015em] text-[#0f172a]">
                {{ item.title }}
              </h2>
              <p class="mt-1.5 text-[12px] font-medium text-[#64748b]">{{ item.priority }}</p>
            </div>

            <dl class="space-y-2.5 text-left text-[13.5px] leading-[1.55] sm:text-justify">
              <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
                <dt class="font-medium text-[#64748b]">{{ isEn ? 'Current state' : 'Kondisi saat ini' }}</dt>
                <dd class="text-[#334155]">{{ item.current }}</dd>
              </div>
              <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
                <dt class="font-medium text-[#64748b]">{{ isEn ? 'Proposed upgrade' : 'Target lanjutan' }}</dt>
                <dd class="font-medium text-[#0f172a]">{{ item.target }}</dd>
              </div>
              <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
                <dt class="font-medium text-[#64748b]">{{ isEn ? 'Why it matters' : 'Manfaat' }}</dt>
                <dd class="text-[#475569]">{{ item.benefit }}</dd>
              </div>
              <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
                <dt class="font-medium text-[#64748b]">{{ isEn ? 'How to run' : 'Cara pengerjaan' }}</dt>
                <dd class="text-[#475569]">{{ item.how }}</dd>
              </div>
            </dl>
          </div>
        </div>
      </section>

      <!-- Compact Roadmap Summary Table -->
      <section>
        <h2 class="mb-4 text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
          {{ isEn ? 'Suggested sequence' : 'Tahapan pengembangan yang disarankan' }}
        </h2>
        <p class="mb-2 text-[11.5px] text-[#64748b] md:hidden">
          {{ isEn ? 'Swipe table horizontally →' : 'Geser tabel ke samping →' }}
        </p>
        <div class="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
          <table class="w-full min-w-[600px] border-collapse border-y border-[#0f172a] text-left text-[13.5px]">
            <thead>
              <tr class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
                <th class="py-2.5 pr-4">{{ isEn ? 'Horizon' : 'Tahap' }}</th>
                <th class="py-2.5 pr-4">{{ isEn ? 'Main focus' : 'Fokus utama' }}</th>
                <th class="py-2.5">{{ isEn ? 'Expected output' : 'Luaran yang diharapkan' }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#e5e7eb]">
              <tr v-for="r in roadmapSummary" :key="r.phase">
                <td class="py-3 pr-4 font-semibold text-[#0f172a] whitespace-nowrap">{{ r.phase }}</td>
                <td class="py-3 pr-4 text-[#334155]">{{ r.scope }}</td>
                <td class="py-3 text-[#475569]">{{ r.output }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  </article>
</template>

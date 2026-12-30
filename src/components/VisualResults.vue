<script setup lang="ts">
import { computed, ref } from 'vue';
import type { SummaryDocument, VillageSummary } from '../types/spatial';
import { useI18n } from '../composables/useI18n';

const props = defineProps<{
  summary: SummaryDocument | null;
}>();

const emit = defineEmits<{
  (e: 'zoom-village', village: VillageSummary): void;
}>();

const { isEn, locale } = useI18n();
const activeVillage = ref<VillageSummary | null>(null);

const villages = computed(() => props.summary?.desa ?? []);
const meta = computed(() => props.summary?.metadata.ringkasan_kecamatan ?? null);

// RDTR vs RTRW asymmetry metrics (real computed sums)
const asymmetry = computed(() => {
  const list = villages.value;
  const rdtr = list.filter((v) => v.basis_rencana.includes('RDTR'));
  const rtrw = list.filter((v) => v.basis_rencana.includes('RTRW'));
  const sum = (arr: VillageSummary[], fn: (v: VillageSummary) => number) =>
    arr.reduce((a, b) => a + fn(b), 0);

  const totHa = Math.max(sum(list, (v) => v.luas_total_ha), 1);
  const totBld = Math.max(sum(list, (v) => v.jumlah_bangunan_osm ?? 0), 1);

  const rdtrHa = sum(rdtr, (v) => v.luas_total_ha);
  const rtrwHa = sum(rtrw, (v) => v.luas_total_ha);
  const rdtrBld = sum(rdtr, (v) => v.jumlah_bangunan_osm ?? 0);
  const rtrwBld = sum(rtrw, (v) => v.jumlah_bangunan_osm ?? 0);
  const rdtrZ3 = sum(rdtr, (v) => v.luas_z3_ha);
  const rtrwZ3 = sum(rtrw, (v) => v.luas_z3_ha);

  return [
    {
      label: isEn.value ? 'Land area share' : 'Porsi luas wilayah',
      aPct: (100 * rdtrHa) / totHa,
      bPct: (100 * rtrwHa) / totHa,
      aText: `${((100 * rdtrHa) / totHa).toFixed(1)}% (${Math.round(rdtrHa).toLocaleString(locale.value === 'en' ? 'en-US' : 'id-ID')} ha)`,
      bText: `${((100 * rtrwHa) / totHa).toFixed(1)}% (${Math.round(rtrwHa).toLocaleString(locale.value === 'en' ? 'en-US' : 'id-ID')} ha)`,
    },
    {
      label: isEn.value ? 'Mapped OSM buildings' : 'Sebaran bangunan OSM',
      aPct: (100 * rdtrBld) / totBld,
      bPct: (100 * rtrwBld) / totBld,
      aText: `${((100 * rdtrBld) / totBld).toFixed(1)}% (${rdtrBld.toLocaleString(locale.value === 'en' ? 'en-US' : 'id-ID')})`,
      bText: `${((100 * rtrwBld) / totBld).toFixed(1)}% (${rtrwBld.toLocaleString(locale.value === 'en' ? 'en-US' : 'id-ID')})`,
    },
    {
      label: isEn.value ? 'Share in strict control (Z3)' : 'Porsi lahan di Zona Ketat (Z3)',
      aPct: rdtrHa > 0 ? (100 * rdtrZ3) / rdtrHa : 0,
      bPct: rtrwHa > 0 ? (100 * rtrwZ3) / rtrwHa : 0,
      aText: `${(rdtrHa > 0 ? (100 * rdtrZ3) / rdtrHa : 0).toFixed(1)}%`,
      bText: `${(rtrwHa > 0 ? (100 * rtrwZ3) / rtrwHa : 0).toFixed(1)}%`,
    },
  ];
});

// Scatter plot: Mean Slope (%) vs Strict Control Zone Z3 (%)
const W = 520;
const H = 260;
const PAD = { l: 44, r: 18, t: 16, b: 36 };
const plotW = W - PAD.l - PAD.r;
const plotH = H - PAD.t - PAD.b;

const xScale = (slope: number) => PAD.l + (Math.min(Math.max(slope, 0), 52) / 52) * plotW;
const yScale = (z3: number) => PAD.t + plotH - (Math.min(Math.max(z3, 0), 100) / 100) * plotH;
const rScale = (ha: number) => Math.max(4.5, Math.min(13.5, Math.sqrt(ha) * 0.145));

// Simple Pearson correlation r (slope vs Z3) for scientific readout
const pearsonR = computed(() => {
  const list = villages.value;
  if (list.length < 3) return 0;
  const xs = list.map((v) => v.lereng_rata_pct ?? 0);
  const ys = list.map((v) => v.pct_dikendalikan_ketat);
  const mx = xs.reduce((a, b) => a + b, 0) / xs.length;
  const my = ys.reduce((a, b) => a + b, 0) / ys.length;
  let num = 0;
  let dx = 0;
  let dy = 0;
  for (let i = 0; i < list.length; i++) {
    num += (xs[i] - mx) * (ys[i] - my);
    dx += (xs[i] - mx) ** 2;
    dy += (ys[i] - my) ** 2;
  }
  return dx > 0 && dy > 0 ? num / Math.sqrt(dx * dy) : 0;
});

const mrbBars = computed(() => {
  const rk = meta.value;
  if (!rk) return [];
  return [
    { key: '0-100 m', label: '0–100 m' },
    { key: '100-250 m', label: '100–250 m' },
    { key: '250-500 m', label: '250–500 m' },
    { key: '>500 m', label: '>500 m' },
  ].map((b) => ({
    label: b.label,
    road: rk.multi_ring_buffer_jalan_pct[b.key] ?? 0,
    river: rk.multi_ring_buffer_sungai_pct[b.key] ?? 0,
  }));
});

function fmtNum(n: number, d = 1): string {
  return n.toLocaleString(locale.value === 'en' ? 'en-US' : 'id-ID', {
    minimumFractionDigits: d,
    maximumFractionDigits: d,
  });
}
</script>

<template>
  <section class="border-b border-[#e5e7eb] pb-12">
    <div class="mb-6">
      <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
        {{ isEn ? 'Visual reading of the findings' : 'Baca cepat hasil penelitian (visual)' }}
      </h2>
      <p class="mt-1 max-w-[68ch] text-[14px] text-[#64748b]">
        {{
          isEn
            ? 'Three charts summarizing why coastal RDTR villages concentrate development while steep upland RTRW villages require strict control.'
            : 'Tiga grafik inti agar peneliti maupun masyarakat awam langsung memahami hubungan kemiringan lahan, batas rencana RDTR/RTRW, dan jarak rumah.'
        }}
      </p>
    </div>

    <div class="grid gap-10 lg:grid-cols-[1.28fr_1fr]">
      <!-- 1. Interactive Scientific Scatter Plot: Slope (%) vs Z3 (%) -->
      <figure class="flex flex-col">
        <div class="mb-2 flex flex-wrap items-baseline justify-between gap-2">
          <figcaption class="text-[14.5px] font-semibold text-[#0f172a]">
            {{ isEn ? 'Mean village slope vs strict control share (Z3)' : 'Kemiringan lereng desa vs porsi Zona Ketat (Z3)' }}
          </figcaption>
          <span class="font-mono-num text-[12px] text-[#64748b]">
            n = {{ villages.length }} · r = {{ pearsonR.toFixed(2) }}
          </span>
        </div>

        <div class="relative bg-white border-y border-[#e5e7eb] py-3">
          <svg
            :viewBox="`0 0 ${W} ${H}`"
            class="h-auto w-full select-none"
            role="img"
            :aria-label="isEn ? 'Scatter plot of village slope versus strict control share' : 'Diagram pencar kemiringan lereng desa dibanding porsi Zona Ketat'"
          >
            <!-- Horizontal gridlines -->
            <g v-for="yt in [0, 25, 50, 75, 100]" :key="`y-${yt}`">
              <line
                :x1="PAD.l"
                :x2="W - PAD.r"
                :y1="yScale(yt)"
                :y2="yScale(yt)"
                :stroke="yt === 0 ? '#0f172a' : '#e5e7eb'"
                :stroke-width="yt === 0 ? 1 : 0.75"
              />
              <text
                :x="PAD.l - 7"
                :y="yScale(yt) + 3.5"
                text-anchor="end"
                font-size="10"
                fill="#64748b"
              >
                {{ yt }}%
              </text>
            </g>

            <!-- Vertical ticks -->
            <g v-for="xt in [0, 10, 20, 30, 40, 50]" :key="`x-${xt}`">
              <line
                :x1="xScale(xt)"
                :x2="xScale(xt)"
                :y1="PAD.t + plotH"
                :y2="PAD.t + plotH + 4"
                stroke="#64748b"
                stroke-width="0.75"
              />
              <text
                :x="xScale(xt)"
                :y="PAD.t + plotH + 16"
                text-anchor="middle"
                font-size="10"
                fill="#64748b"
              >
                {{ xt }}%
              </text>
            </g>

            <!-- X axis label -->
            <text
              :x="PAD.l + plotW / 2"
              :y="H - 4"
              text-anchor="middle"
              font-size="10.5"
              fill="#334155"
            >
              {{ isEn ? 'Mean village slope (%)' : 'Kemiringan lereng rata-rata desa (%)' }}
            </text>

            <!-- 40% regulatory reference line -->
            <line
              :x1="xScale(40)"
              :x2="xScale(40)"
              :y1="PAD.t"
              :y2="PAD.t + plotH"
              stroke="#a9322a"
              stroke-width="0.9"
              stroke-dasharray="3 3"
              opacity="0.7"
            />
            <text
              :x="xScale(40) - 4"
              :y="PAD.t + 10"
              text-anchor="end"
              font-size="9"
              fill="#84231d"
            >
              {{ isEn ? '40% limit' : 'Batas 40%' }}
            </text>

            <!-- Data points (hover on desktop, tap to inspect & explicit Zoom button on touch/all) -->
            <g v-for="v in villages" :key="v.kode_desa">
              <circle
                :cx="xScale(v.lereng_rata_pct ?? 0)"
                :cy="yScale(v.pct_dikendalikan_ketat)"
                :r="rScale(v.luas_total_ha)"
                :fill="v.basis_rencana.includes('RDTR') ? '#0f172a' : '#a9322a'"
                :fill-opacity="activeVillage?.kode_desa === v.kode_desa ? 0.95 : 0.72"
                :stroke="activeVillage?.kode_desa === v.kode_desa ? '#0f172a' : '#ffffff'"
                :stroke-width="activeVillage?.kode_desa === v.kode_desa ? 2 : 1"
                class="cursor-pointer transition-[fill-opacity,stroke-width] duration-150"
                @mouseenter="activeVillage = v"
                @click="activeVillage = v"
              />
            </g>

            <!-- Static landmark labels for readability -->
            <text :x="xScale(5.8) + 8" :y="yScale(1.3) - 4" font-size="9" fill="#0f172a" font-weight="600">Motabang</text>
            <text :x="xScale(14.2) + 8" :y="yScale(29.9) + 3" font-size="9" fill="#0f172a">Lolak</text>
            <text :x="xScale(46.5) - 9" :y="yScale(87.3) - 6" text-anchor="end" font-size="9" fill="#84231d" font-weight="600">Pindol</text>
            <text :x="xScale(36.4) - 15" :y="yScale(67.4) - 6" text-anchor="end" font-size="9" fill="#475569">Buntalo Timur</text>
          </svg>
        </div>

        <!-- Legend + Dynamic hover caption -->
        <div class="mt-2.5 flex flex-wrap items-center justify-between gap-2 text-[12px] text-[#64748b]">
          <div class="flex flex-wrap items-center gap-4">
            <span class="inline-flex items-center gap-1.5">
              <span class="h-2.5 w-2.5 rounded-full bg-[#0f172a]" /> RDTR (12)
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="h-2.5 w-2.5 rounded-full bg-[#a9322a]/80" /> RTRW (14)
            </span>
            <span>{{ isEn ? 'Bubble = village area · tap dot to inspect' : 'Ukuran titik = luas desa · ketuk titik untuk detail' }}</span>
          </div>
        </div>

        <p class="mt-2 min-h-[38px] text-[13px] leading-[1.5] text-[#475569]">
          <template v-if="activeVillage">
            <strong class="font-semibold text-[#0f172a]">{{ activeVillage.nama_desa }}</strong>
            ({{ activeVillage.basis_rencana.includes('RDTR') ? 'RDTR' : 'RTRW' }}) —
            {{ isEn ? 'slope' : 'lereng' }} <span class="font-mono-num font-medium text-[#0f172a]">{{ fmtNum(activeVillage.lereng_rata_pct ?? 0) }}%</span>,
            Zona 3 <span class="font-mono-num font-medium text-[#84231d]">{{ fmtNum(activeVillage.pct_dikendalikan_ketat) }}%</span>,
            {{ isEn ? 'area' : 'luas' }} <span class="font-mono-num">{{ fmtNum(activeVillage.luas_total_ha) }} ha</span>,
            <span class="font-mono-num">{{ activeVillage.jumlah_bangunan_osm ?? 0 }}</span> {{ isEn ? 'OSM buildings.' : 'bangunan OSM.' }}
            <button
              type="button"
              class="ml-1 inline font-semibold text-[#0f172a] underline underline-offset-2"
              @click="emit('zoom-village', activeVillage)"
            >
              {{ isEn ? 'Zoom on map →' : 'Lihat di peta →' }}
            </button>
          </template>
          <template v-else>
            {{
              isEn
                ? 'Takeaway: steeper villages almost always contain higher strict-control area (Z3). Hover or tap any dot to inspect a village.'
                : 'Intinya: semakin curam suatu desa, semakin luas zona merah (Z3) yang harus dibatasi. Arahkan kursor atau ketuk titik untuk melihat detail desa.'
            }}
          </template>
        </p>
      </figure>

      <!-- Right stack: 2 crisp paired-bar analytical takeaways -->
      <div class="flex flex-col justify-between gap-8">
        <!-- 2. RDTR vs RTRW Asymmetry -->
        <figure>
          <figcaption class="mb-1 text-[14.5px] font-semibold text-[#0f172a]">
            {{ isEn ? 'RDTR (12) vs RTRW (14) imbalance' : 'Ketimpangan 12 desa RDTR vs 14 desa RTRW' }}
          </figcaption>
          <p class="mb-4 text-[12.5px] text-[#64748b]">
            {{
              isEn
                ? 'RDTR villages hold most buildings on a small coastal strip; RTRW holds most steep land.'
                : 'Mayoritas rumah menumpuk di area sempit RDTR; sebagian besar lahan curam berada di wilayah RTRW.'
            }}
          </p>

          <div class="space-y-4">
            <div v-for="row in asymmetry" :key="row.label">
              <p class="mb-1.5 text-[12.5px] font-medium text-[#0f172a]">{{ row.label }}</p>
              <div class="space-y-2 sm:space-y-1.5">
                <div class="space-y-1 sm:grid sm:grid-cols-[44px_1fr_auto] sm:items-center sm:gap-2 sm:space-y-0 text-[11.5px]">
                  <div class="flex items-center justify-between sm:contents">
                    <span class="font-medium text-[#0f172a]">RDTR</span>
                    <span class="font-mono-num text-[#334155] sm:order-3 sm:min-w-[108px] sm:text-right">{{ row.aText }}</span>
                  </div>
                  <div class="h-2 bg-[#f1f5f9] sm:order-2">
                    <div class="bar-grow h-full bg-[#0f172a]" :style="{ width: `${row.aPct}%` }" />
                  </div>
                </div>
                <div class="space-y-1 sm:grid sm:grid-cols-[44px_1fr_auto] sm:items-center sm:gap-2 sm:space-y-0 text-[11.5px]">
                  <div class="flex items-center justify-between sm:contents">
                    <span class="text-[#64748b]">RTRW</span>
                    <span class="font-mono-num text-[#64748b] sm:order-3 sm:min-w-[108px] sm:text-right">{{ row.bText }}</span>
                  </div>
                  <div class="h-2 bg-[#f1f5f9] sm:order-2">
                    <div class="bar-grow h-full bg-[#94a3b8]" :style="{ width: `${row.bPct}%` }" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </figure>

        <!-- 3. Multi-Ring Buffer Visual -->
        <figure v-if="mrbBars.length" class="border-t border-[#e5e7eb] pt-6">
          <div class="mb-3 flex flex-wrap items-baseline justify-between gap-2">
            <figcaption class="text-[14.5px] font-semibold text-[#0f172a]">
              {{ isEn ? 'Distance of 7,506 buildings to roads & rivers' : 'Jarak 7.506 bangunan ke jalan & sungai' }}
            </figcaption>
            <div class="flex gap-3 text-[11.5px] text-[#64748b]">
              <span class="inline-flex items-center gap-1"><span class="h-2 w-2.5 bg-[#0f172a]" /> {{ isEn ? 'Roads' : 'Jalan' }}</span>
              <span class="inline-flex items-center gap-1"><span class="h-2 w-2.5 bg-[#3b82f6]" /> {{ isEn ? 'Rivers' : 'Sungai' }}</span>
            </div>
          </div>

          <div class="grid grid-cols-4 gap-1.5 border-b border-[#0f172a] pb-2 sm:gap-3">
            <div v-for="b in mrbBars" :key="b.label" class="flex flex-col items-center">
              <div class="flex h-[84px] w-full items-end justify-center gap-1 sm:gap-1.5">
                <div class="flex w-3.5 flex-col items-center sm:w-4">
                  <span class="mb-0.5 font-mono-num text-[9.5px] font-semibold text-[#0f172a]">{{ b.road.toFixed(0) }}%</span>
                  <div class="bar-grow w-full bg-[#0f172a]" :style="{ height: `${Math.max((b.road / 100) * 66, 2)}px`, transformOrigin: 'bottom center' }" />
                </div>
                <div class="flex w-3.5 flex-col items-center sm:w-4">
                  <span class="mb-0.5 font-mono-num text-[9.5px] font-semibold text-[#1d4ed8]">{{ b.river.toFixed(0) }}%</span>
                  <div class="bar-grow w-full bg-[#3b82f6]" :style="{ height: `${Math.max((b.river / 100) * 66, 2)}px`, transformOrigin: 'bottom center' }" />
                </div>
              </div>
              <span class="mt-1.5 whitespace-nowrap font-mono-num text-[10px] text-[#475569] sm:text-[10.5px]">{{ b.label }}</span>
            </div>
          </div>
          <p class="mt-2 text-[12.5px] text-[#64748b]">
            {{
              isEn
                ? 'Nearly every mapped building hugs a road (98.56% under 100 m), while only 2.90% (~218 buildings) sit within 100 m of mapped streams.'
                : 'Hampir seluruh bangunan menempel di jalur jalan (98,56% di bawah 100 m), sedangkan 2,90% (~218 bangunan) berada dekat sungai.'
            }}
          </p>
        </figure>
      </div>
    </div>
  </section>
</template>

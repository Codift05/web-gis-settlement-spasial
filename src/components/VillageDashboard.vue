<script setup lang="ts">
import { computed, ref } from 'vue';
import type { SummaryDocument, VillageSummary } from '../types/spatial';
import { useI18n } from '../composables/useI18n';
import VisualResults from './VisualResults.vue';

const props = defineProps<{
  summary: SummaryDocument | null;
}>();

const emit = defineEmits<{
  (e: 'zoom-village', village: VillageSummary): void;
}>();

const { locale, t, trPattern } = useI18n();

const search = ref('');
const basisFilter = ref<'all' | 'RDTR' | 'RTRW'>('all');
const sortKey = ref<'nama_desa' | 'luas_total_ha' | 'jumlah_bangunan_osm' | 'lereng_rata_pct' | 'nna_t' | 'kb_unit_ha' | 'pct_dikendalikan_ketat'>('nama_desa');
const sortAsc = ref(true);

const allVillages = computed(() => props.summary?.desa ?? []);
const districtMeta = computed(() => props.summary?.metadata.ringkasan_kecamatan ?? null);

// Rounding helper yang menjamin 3 persentase selalu berjumlah tepat 100.0%
function exactTriplePct(a1: number, a2: number, a3: number): [string, string, string] {
  const tot = Math.max(a1 + a2 + a3, 1);
  const p1 = Math.round((1000 * a1) / tot) / 10;
  const p2 = Math.round((1000 * a2) / tot) / 10;
  const p3 = Math.round((1000 - p1 * 10 - p2 * 10)) / 10;
  return [p1.toFixed(1), p2.toFixed(1), Math.max(p3, 0).toFixed(1)];
}

const stats = computed(() => {
  const list = allVillages.value;
  const rdtr = list.filter((v) => v.basis_rencana.includes('RDTR'));
  const rtrw = list.filter((v) => v.basis_rencana.includes('RTRW'));
  const sum = (arr: VillageSummary[], fn: (v: VillageSummary) => number) =>
    arr.reduce((acc, v) => acc + fn(v), 0);

  const z1Total = sum(list, (v) => v.luas_z1_ha);
  const z2Total = sum(list, (v) => v.luas_z2_ha);
  const z3Total = sum(list, (v) => v.luas_z3_ha);
  const [p1, p2, p3] = exactTriplePct(z1Total, z2Total, z3Total);

  const groupShare = (arr: VillageSummary[]) => {
    const a1 = sum(arr, (v) => v.luas_z1_ha);
    const a2 = sum(arr, (v) => v.luas_z2_ha);
    const a3 = sum(arr, (v) => v.luas_z3_ha);
    const tot = Math.max(a1 + a2 + a3, 1);
    const [sp1, sp2, sp3] = exactTriplePct(a1, a2, a3);
    return {
      count: arr.length,
      totalHa: Math.round(sum(arr, (v) => v.luas_total_ha)),
      w1: (100 * a1) / tot,
      w2: (100 * a2) / tot,
      w3: (100 * a3) / tot,
      sp1,
      sp2,
      sp3,
    };
  };

  return {
    totalVillages: list.length,
    totalHa: Math.round(sum(list, (v) => v.luas_total_ha)),
    rdtrCount: rdtr.length,
    rtrwCount: rtrw.length,
    p1,
    p2,
    p3,
    z1Ha: Math.round(z1Total),
    z2Ha: Math.round(z2Total),
    z3Ha: Math.round(z3Total),
    rdtrShare: groupShare(rdtr),
    rtrwShare: groupShare(rtrw),
  };
});

const mrbRows = computed(() => {
  const rk = districtMeta.value;
  if (!rk) return [];
  const bands = ['0-100 m', '100-250 m', '250-500 m', '>500 m'];
  return bands.map((band) => ({
    band,
    road: (rk.multi_ring_buffer_jalan_pct[band] ?? 0).toFixed(2),
    river: (rk.multi_ring_buffer_sungai_pct[band] ?? 0).toFixed(2),
  }));
});

function isMissingSample(v: VillageSummary): boolean {
  return v.pola_sebaran === 'Sampel Kurang';
}

const filtered = computed(() => {
  const q = search.value.trim().toLowerCase();
  const rows = allVillages.value.filter((v) => {
    if (basisFilter.value === 'RDTR' && !v.basis_rencana.includes('RDTR')) return false;
    if (basisFilter.value === 'RTRW' && !v.basis_rencana.includes('RTRW')) return false;
    if (
      q &&
      !v.nama_desa.toLowerCase().includes(q) &&
      !v.pola_sebaran.toLowerCase().includes(q) &&
      !trPattern(v.pola_sebaran).toLowerCase().includes(q)
    ) {
      return false;
    }
    return true;
  });

  rows.sort((a, b) => {
    // Saat mengurutkan NNA, taruh desa tanpa sampel OSM selalu di paling bawah
    if (sortKey.value === 'nna_t') {
      const am = isMissingSample(a);
      const bm = isMissingSample(b);
      if (am !== bm) return am ? 1 : -1;
    }
    const av = a[sortKey.value] ?? 0;
    const bv = b[sortKey.value] ?? 0;
    const cmp = typeof av === 'string' && typeof bv === 'string' ? av.localeCompare(bv, 'id') : Number(av) - Number(bv);
    return sortAsc.value ? cmp : -cmp;
  });

  return rows;
});

function setSort(key: typeof sortKey.value) {
  if (sortKey.value === key) {
    sortAsc.value = !sortAsc.value;
  } else {
    sortKey.value = key;
    sortAsc.value = key === 'nama_desa';
  }
}

function fmtInt(n: number): string {
  return n.toLocaleString(locale.value === 'en' ? 'en-US' : 'id-ID');
}

function fmtDec(n: number, d = 1): string {
  return n.toFixed(d);
}
</script>

<template>
  <article class="mx-auto max-w-[1280px] px-4 py-7 sm:px-6 sm:py-10 lg:px-8">
    <!-- Unified Editorial Header -->
    <header class="flex flex-col gap-3 border-b border-[#0f172a] pb-6 sm:flex-row sm:items-end sm:justify-between sm:pb-7">
      <div>
        <h1 class="text-[26px] font-semibold leading-[1.14] tracking-[-0.03em] text-[#0f172a] sm:text-[38px]" style="text-wrap: balance">
          {{ t.villages.title }}
        </h1>
        <p class="mt-2.5 max-w-[66ch] text-[14.5px] leading-[1.6] text-[#475569] sm:mt-3 sm:text-[15.5px]" style="text-wrap: pretty">
          {{ t.villages.subtitle }}
        </p>
      </div>
      <p
        v-if="summary?.metadata.data_status"
        class="text-[12.5px] font-medium text-[#166534] sm:max-w-[260px] sm:text-right"
      >
        {{ t.villages.protoBanner }}
      </p>
    </header>

    <!-- Editorial 4-metric strip (flat hairline dividers, animated mini proportion bars) -->
    <div class="editorial-stagger-1 mt-7 grid grid-cols-2 gap-x-5 gap-y-6 border-b border-[#e5e7eb] pb-8 sm:mt-10 sm:grid-cols-4 sm:gap-8 sm:pb-10">
      <div>
        <p class="text-[12px] font-medium text-[#64748b] sm:text-[12.5px]">{{ t.villages.statAdmin }}</p>
        <p class="mt-1.5 font-mono-num text-[23px] font-semibold leading-none tracking-[-0.025em] text-[#0f172a] sm:text-[28px]">
          {{ stats.totalVillages }} {{ t.villages.statUnit }}
        </p>
        <p class="mt-2 text-[12px] text-[#64748b] sm:text-[12.5px]">
          {{ fmtInt(stats.totalHa) }} {{ t.villages.haLabel }} · {{ stats.rdtrCount }} RDTR / {{ stats.rtrwCount }} RTRW
        </p>
      </div>
      <div>
        <p class="text-[12px] font-medium text-[#64748b] sm:text-[12.5px]">{{ t.map.legendZ1 }}</p>
        <p class="mt-1.5 font-mono-num text-[23px] font-semibold leading-none tracking-[-0.025em] text-[#11573b] sm:text-[28px]">{{ stats.p1 }}%</p>
        <div class="mt-2.5 h-1.5 w-full bg-[#f1f5f9]">
          <div class="bar-grow h-full bg-[#1e6b4a]" :style="{ width: `${stats.p1}%` }" />
        </div>
        <p class="mt-1.5 text-[12px] text-[#64748b] sm:text-[12.5px]">{{ fmtInt(stats.z1Ha) }} ha · {{ t.villages.statZ1Sub }}</p>
      </div>
      <div>
        <p class="text-[12px] font-medium text-[#64748b] sm:text-[12.5px]">{{ t.map.legendZ2 }}</p>
        <p class="mt-1.5 font-mono-num text-[23px] font-semibold leading-none tracking-[-0.025em] text-[#7a5200] sm:text-[28px]">{{ stats.p2 }}%</p>
        <div class="mt-2.5 h-1.5 w-full bg-[#f1f5f9]">
          <div class="bar-grow h-full bg-[#b27b09]" :style="{ width: `${stats.p2}%` }" />
        </div>
        <p class="mt-1.5 text-[12px] text-[#64748b] sm:text-[12.5px]">{{ fmtInt(stats.z2Ha) }} ha · {{ t.villages.statZ2Sub }}</p>
      </div>
      <div>
        <p class="text-[12px] font-medium text-[#64748b] sm:text-[12.5px]">{{ t.map.legendZ3 }}</p>
        <p class="mt-1.5 font-mono-num text-[23px] font-semibold leading-none tracking-[-0.025em] text-[#84231d] sm:text-[28px]">{{ stats.p3 }}%</p>
        <div class="mt-2.5 h-1.5 w-full bg-[#f1f5f9]">
          <div class="bar-grow h-full bg-[#a9322a]" :style="{ width: `${stats.p3}%` }" />
        </div>
        <p class="mt-1.5 text-[12px] text-[#64748b] sm:text-[12.5px]">{{ fmtInt(stats.z3Ha) }} ha · {{ t.villages.statZ3Sub }}</p>
      </div>
    </div>

    <!-- Interactive Scientific Visual Explorer (Layman-friendly charts from real data) -->
    <VisualResults
      class="editorial-stagger-2 mt-10"
      :summary="summary"
      @zoom-village="emit('zoom-village', $event)"
    />

    <!-- RDTR vs RTRW stacked composition (animated, borderless editorial layout) -->
    <div class="editorial-stagger-2 mt-10 border-b border-[#e5e7eb] pb-10">
      <div class="mb-5 flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
        <h2 class="text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
          {{ t.villages.chartTitle }}
        </h2>
        <div class="flex flex-wrap items-center gap-4 text-[12.5px] text-[#475569]">
          <span class="flex items-center gap-1.5">
            <span class="inline-block h-2.5 w-3 rounded-[1px] bg-[#1e6b4a]" /> {{ t.map.legendZ1 }}
          </span>
          <span class="flex items-center gap-1.5">
            <span class="inline-block h-2.5 w-3 rounded-[1px] bg-[#b27b09]" /> {{ t.map.legendZ2 }}
          </span>
          <span class="flex items-center gap-1.5">
            <span class="inline-block h-2.5 w-3 rounded-[1px] bg-[#a9322a]" /> {{ t.map.legendZ3 }}
          </span>
        </div>
      </div>

      <div class="space-y-4">
        <div>
          <div class="mb-1.5 flex flex-wrap justify-between gap-2 text-[13.5px]">
            <span class="font-medium text-[#0f172a]">
              {{ t.villages.rdtrGroup }} ({{ stats.rdtrShare.count }} {{ t.villages.desaWord }} · {{ fmtInt(stats.rdtrShare.totalHa) }} ha)
            </span>
            <span class="font-mono-num text-[12.5px] text-[#64748b]">
              {{ stats.rdtrShare.sp1 }}% · {{ stats.rdtrShare.sp2 }}% · {{ stats.rdtrShare.sp3 }}%
            </span>
          </div>
          <div class="flex h-5 w-full overflow-hidden bg-[#f1f5f9]">
            <div class="bar-grow bg-[#1e6b4a]" :style="{ width: `${stats.rdtrShare.w1}%` }" />
            <div class="bar-grow bg-[#b27b09]" :style="{ width: `${stats.rdtrShare.w2}%` }" />
            <div class="bar-grow bg-[#a9322a]" :style="{ width: `${stats.rdtrShare.w3}%` }" />
          </div>
        </div>

        <div>
          <div class="mb-1.5 flex flex-wrap justify-between gap-2 text-[13.5px]">
            <span class="font-medium text-[#0f172a]">
              {{ t.villages.rtrwGroup }} ({{ stats.rtrwShare.count }} {{ t.villages.desaWord }} · {{ fmtInt(stats.rtrwShare.totalHa) }} ha)
            </span>
            <span class="font-mono-num text-[12.5px] text-[#64748b]">
              {{ stats.rtrwShare.sp1 }}% · {{ stats.rtrwShare.sp2 }}% · {{ stats.rtrwShare.sp3 }}%
            </span>
          </div>
          <div class="flex h-5 w-full overflow-hidden bg-[#f1f5f9]">
            <div class="bar-grow bg-[#1e6b4a]" :style="{ width: `${stats.rtrwShare.w1}%` }" />
            <div class="bar-grow bg-[#b27b09]" :style="{ width: `${stats.rtrwShare.w2}%` }" />
            <div class="bar-grow bg-[#a9322a]" :style="{ width: `${stats.rtrwShare.w3}%` }" />
          </div>
        </div>
      </div>
    </div>

    <!-- Real Multi-Ring Buffer & ERA5 Rainfall panels (flat hairline, zero cards) -->
    <div v-if="districtMeta" class="editorial-stagger-3 mt-10 mb-12 grid gap-10 md:grid-cols-2">
      <div>
        <h2 class="mb-3 text-[16px] font-semibold text-[#0f172a]">{{ t.villages.mrbTitle }}</h2>
        <table class="w-full border-collapse border-y border-[#0f172a] text-left text-[13px]">
          <thead>
            <tr class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
              <th class="py-2">{{ t.villages.mrbDistCol }}</th>
              <th class="py-2 text-right">{{ t.villages.mrbRoadCol }}</th>
              <th class="py-2 text-right">{{ t.villages.mrbRiverCol }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-[#e5e7eb]">
            <tr v-for="row in mrbRows" :key="row.band">
              <td class="py-2 font-mono-num text-[#0f172a]">{{ row.band }}</td>
              <td class="py-2 text-right font-mono-num text-[#0f172a]">{{ row.road }}%</td>
              <td class="py-2 text-right font-mono-num text-[#0f172a]">{{ row.river }}%</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div>
        <h2 class="mb-3 text-[16px] font-semibold text-[#0f172a]">{{ t.villages.rainTitle }}</h2>
        <dl class="divide-y divide-[#e5e7eb] border-y border-[#0f172a] text-[13px]">
          <div v-for="st in districtMeta.stasiun_hujan_era5" :key="st.label" class="flex items-center justify-between gap-3 py-2">
            <dt class="text-[#334155]">{{ st.label }}</dt>
            <dd class="font-mono-num font-medium text-[#0f172a] whitespace-nowrap">
              {{ fmtInt(Math.round(st.mean_annual_mm)) }} {{ locale === 'en' ? 'mm/yr' : 'mm/th' }}
            </dd>
          </div>
        </dl>
      </div>
    </div>

    <!-- Filter & Search toolbar (matching minimal underline tabs) -->
    <div class="mb-3 flex flex-col gap-3 border-b border-[#e2eaf4] sm:mb-4 sm:flex-row sm:items-end sm:justify-between">
      <div class="no-scrollbar flex items-center gap-4 overflow-x-auto sm:gap-5">
        <button
          v-for="tab in [
            { id: 'all', label: `${t.villages.filterAll} (${stats.totalVillages})` },
            { id: 'RDTR', label: `RDTR (${stats.rdtrCount})` },
            { id: 'RTRW', label: `RTRW (${stats.rtrwCount})` },
          ]"
          :key="tab.id"
          type="button"
          class="filter-tab -mb-px shrink-0"
          :data-active="basisFilter === tab.id"
          @click="basisFilter = tab.id as 'all' | 'RDTR' | 'RTRW'"
        >
          {{ tab.label }}
        </button>
      </div>

      <input
        v-model="search"
        type="search"
        :placeholder="t.villages.searchPlaceholder"
        class="mb-2 h-10 w-full rounded-[8px] border border-[#dce6f2] bg-white px-3 text-[16px] text-[#0f172a] transition-colors focus:border-[#0f172a] sm:h-9 sm:w-64 sm:text-[13.5px]"
      />
    </div>

    <p class="mb-2 text-[11.5px] text-[#64748b] lg:hidden">
      {{ locale === 'en' ? 'Swipe table horizontally to view all columns →' : 'Geser tabel ke samping untuk melihat semua kolom →' }}
    </p>

    <!-- Economist hairline 26-village table -->
    <div class="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
      <table class="w-full min-w-[1060px] border-collapse border-y border-[#0f172a] text-left text-[13.5px]">
        <thead class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
          <tr>
            <th class="cursor-pointer whitespace-nowrap px-4 py-3 hover:text-[#111111]" @click="setSort('nama_desa')">
              {{ t.villages.colVillage }} {{ sortKey === 'nama_desa' ? (sortAsc ? '↑' : '↓') : '' }}
            </th>
            <th class="whitespace-nowrap px-3 py-3">{{ t.villages.colBasis }}</th>
            <th class="cursor-pointer whitespace-nowrap px-3 py-3 text-right hover:text-[#111111]" @click="setSort('luas_total_ha')">
              {{ t.villages.colArea }} {{ sortKey === 'luas_total_ha' ? (sortAsc ? '↑' : '↓') : '' }}
            </th>
            <th class="cursor-pointer whitespace-nowrap px-3 py-3 text-right hover:text-[#111111]" @click="setSort('jumlah_bangunan_osm')">
              {{ t.villages.colBld }} {{ sortKey === 'jumlah_bangunan_osm' ? (sortAsc ? '↑' : '↓') : '' }}
            </th>
            <th class="cursor-pointer whitespace-nowrap px-3 py-3 text-right hover:text-[#111111]" @click="setSort('lereng_rata_pct')">
              {{ t.villages.colSlope }} {{ sortKey === 'lereng_rata_pct' ? (sortAsc ? '↑' : '↓') : '' }}
            </th>
            <th class="cursor-pointer whitespace-nowrap px-3 py-3 text-right hover:text-[#111111]" @click="setSort('nna_t')">
              {{ t.villages.colNna }} {{ sortKey === 'nna_t' ? (sortAsc ? '↑' : '↓') : '' }}
            </th>
            <th class="whitespace-nowrap px-3 py-3 text-right">{{ t.villages.colZ }}</th>
            <th class="whitespace-nowrap px-3 py-3">{{ t.villages.colPattern }}</th>
            <th class="whitespace-nowrap px-3 py-3 text-right">{{ t.villages.colKlt }}</th>
            <th class="cursor-pointer whitespace-nowrap px-3 py-3 text-right hover:text-[#111111]" @click="setSort('kb_unit_ha')">
              {{ t.villages.colKb }} {{ sortKey === 'kb_unit_ha' ? (sortAsc ? '↑' : '↓') : '' }}
            </th>
            <th class="cursor-pointer whitespace-nowrap px-3 py-3 hover:text-[#111111]" @click="setSort('pct_dikendalikan_ketat')">
              {{ t.villages.colShare }} {{ sortKey === 'pct_dikendalikan_ketat' ? (sortAsc ? '↑' : '↓') : '' }}
            </th>
            <th class="whitespace-nowrap px-4 py-3 text-right">{{ t.villages.colMap }}</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[#eef3f9]">
          <tr v-for="v in filtered" :key="v.kode_desa" class="transition-colors hover:bg-[#fafafa]">
            <td class="whitespace-nowrap px-4 py-2.5 font-medium text-[#111111]">{{ v.nama_desa }}</td>
            <td class="whitespace-nowrap px-3 py-2.5 text-[12.5px] text-[#333333]">
              <span class="inline-flex items-center gap-1.5">
                <span
                  class="inline-block h-2 w-2 rounded-[1px]"
                  :class="v.basis_rencana.includes('RDTR') ? 'bg-[#205c7a]' : 'bg-[#7f7f7a]'"
                />
                {{ v.basis_rencana.includes('RDTR') ? 'RDTR 26/2021' : 'RTRW 2/2014' }}
              </span>
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-right font-mono-num">{{ fmtInt(Math.round(v.luas_total_ha)) }}</td>
            <td class="whitespace-nowrap px-3 py-2.5 text-right font-mono-num">
              {{ v.jumlah_bangunan_osm !== undefined ? fmtInt(v.jumlah_bangunan_osm) : '—' }}
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-right font-mono-num">
              {{ v.lereng_rata_pct !== undefined ? fmtDec(v.lereng_rata_pct, 1) : '—' }}
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-right font-mono-num" :class="isMissingSample(v) ? 'text-[#888888]' : ''">
              {{ isMissingSample(v) ? '—' : v.nna_t.toFixed(3) }}
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-right font-mono-num" :class="isMissingSample(v) ? 'text-[#888888]' : ''">
              {{ isMissingSample(v) ? '—' : v.uji_z.toFixed(2) }}
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-[12.5px]" :class="isMissingSample(v) ? 'text-[#767676]' : 'text-[#333333]'">
              {{ trPattern(v.pola_sebaran) }}
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-right font-mono-num" :class="isMissingSample(v) ? 'text-[#888888]' : ''">
              {{ isMissingSample(v) ? '—' : v.klt_persen.toFixed(2) }}
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-right font-mono-num" :class="isMissingSample(v) ? 'text-[#888888]' : ''">
              {{ isMissingSample(v) ? '—' : v.kb_unit_ha.toFixed(1) }}
            </td>
            <td class="whitespace-nowrap px-3 py-2.5">
              <div class="flex h-2 w-36 overflow-hidden rounded-full bg-[#edf3fb]">
                <div class="bg-[#1e6b4a]" :style="{ width: `${v.pct_dapat_dilanjutkan}%` }" />
                <div class="bg-[#b27b09]" :style="{ width: `${v.pct_dibatasi}%` }" />
                <div class="bg-[#a9322a]" :style="{ width: `${v.pct_dikendalikan_ketat}%` }" />
              </div>
              <p class="mt-1 whitespace-nowrap font-mono-num text-[11.5px] text-[#5c5c5c]">
                {{ fmtDec(v.pct_dapat_dilanjutkan) }}% · {{ fmtDec(v.pct_dibatasi) }}% · {{ fmtDec(v.pct_dikendalikan_ketat) }}%
              </p>
            </td>
            <td class="whitespace-nowrap px-4 py-2.5 text-right">
              <button
                type="button"
                class="btn-t btn-t--secondary btn-t--compact"
                @click="emit('zoom-village', v)"
              >
                {{ t.villages.zoomBtn }}
              </button>
            </td>
          </tr>
          <tr v-if="!filtered.length">
            <td colspan="12" class="px-4 py-10 text-center text-[14px] text-[#5c5c5c]">
              {{ t.villages.noMatch }} "{{ search }}".
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="mt-3 text-[12.5px] leading-relaxed text-[#64748b]">
      {{ t.villages.lowSampleNote }}
    </p>
  </article>
</template>

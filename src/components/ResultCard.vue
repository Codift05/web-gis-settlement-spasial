<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import type { CheckLocationResult, ZoneFeatureCollection } from '../types/spatial';
import { useI18n } from '../composables/useI18n';
import PrintMiniMap from './PrintMiniMap.vue';

const props = defineProps<{
  result: CheckLocationResult | null;
  geojson: ZoneFeatureCollection | null;
  engineLabel: string;
  wasmActive: boolean;
  initNote: string | null;
  isPrototype: boolean;
}>();

const emit = defineEmits<{
  (e: 'check-coords', lat: number, lon: number): void;
  (e: 'use-gps'): void;
}>();

const { isEn, locale, t, trTier, trPp21, trSkl, trConstraint, trAlignment, trInstrument } = useI18n();

const printDate = computed(() =>
  new Intl.DateTimeFormat(locale.value === 'en' ? 'en-US' : 'id-ID', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(new Date()),
);

const latInput = ref('0.852930');
const lonInput = ref('124.028490');
const formError = ref<string | null>(null);
const gpsBusy = ref(false);

watch(
  () => props.result,
  (res) => {
    if (res) {
      latInput.value = res.lat.toFixed(6);
      lonInput.value = res.lon.toFixed(6);
    }
  },
  { immediate: true },
);

const tierStyle = computed(() => {
  const tier = props.result?.zone?.tingkat_kendali ?? '';
  if (tier === 'Dapat Dilanjutkan') {
    return { bg: 'bg-[#ebf7f1]', text: 'text-[#11573b]', border: 'border-transparent', bar: 'bg-[#1e8e62]' };
  }
  if (tier === 'Dibatasi') {
    return { bg: 'bg-[#fef7e2]', text: 'text-[#7a5200]', border: 'border-transparent', bar: 'bg-[#d99a12]' };
  }
  if (tier === 'Dikendalikan Ketat') {
    return { bg: 'bg-[#fdefee]', text: 'text-[#84231d]', border: 'border-transparent', bar: 'bg-[#d1433a]' };
  }
  return { bg: 'bg-[#edf3fb]', text: 'text-[#334155]', border: 'border-transparent', bar: 'bg-[#5b6b82]' };
});

function submitCoords() {
  formError.value = null;
  const lat = Number.parseFloat(latInput.value.replace(',', '.'));
  const lon = Number.parseFloat(lonInput.value.replace(',', '.'));
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
    formError.value = t.value.result.errInvalidNum;
    return;
  }
  if (lat < -90 || lat > 90 || lon < -180 || lon > 180) {
    formError.value = t.value.result.errOutOfRange;
    return;
  }
  emit('check-coords', lat, lon);
}

function triggerGps() {
  formError.value = null;
  if (!navigator.geolocation) {
    formError.value = t.value.result.errNoGeo;
    return;
  }
  gpsBusy.value = true;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      gpsBusy.value = false;
      emit('check-coords', pos.coords.latitude, pos.coords.longitude);
    },
    () => {
      gpsBusy.value = false;
      formError.value = t.value.result.errGeoDenied;
    },
    { enableHighAccuracy: true, timeout: 8000 },
  );
  emit('use-gps');
}

function printSummary() {
  window.print();
}

function formatDistance(m: number): string {
  if (m >= 1000) return `${(m / 1000).toFixed(2)} km`;
  return `${Math.round(m)} m`;
}
</script>

<template>
  <aside class="print-aside flex min-h-0 flex-1 flex-col overflow-y-auto overscroll-contain border-t border-[#e5e7eb] bg-white lg:h-full lg:overflow-hidden lg:border-l lg:border-t-0">
    <!-- Query Controls (clean flat white, zero blue gradient, crisp 8px controls) -->
    <div class="shrink-0 border-b border-[#e5e7eb] bg-white p-3.5 sm:p-5 lg:py-4 no-print">
      <h2 class="text-[15.5px] font-semibold tracking-[-0.015em] text-[#0f172a]">{{ t.result.heading }}</h2>
      <p class="mt-0.5 text-[12.5px] leading-snug text-[#64748b]">
        {{ t.result.intro }}
      </p>

      <form class="mt-2.5 space-y-2.5" @submit.prevent="submitCoords">
        <div class="grid grid-cols-2 gap-2">
          <label class="block">
            <span class="mb-1 block text-[11.5px] font-medium text-[#475569]">{{ t.result.latLabel }}</span>
            <input
              v-model="latInput"
              type="text"
              inputmode="decimal"
              placeholder="0.858000"
              class="h-10 w-full rounded-[8px] border border-[#d1d5db] bg-white px-2.5 font-mono-num text-[16px] text-[#0f172a] transition-colors focus:border-[#0f172a] sm:h-9 sm:text-[13px]"
            />
          </label>
          <label class="block">
            <span class="mb-1 block text-[11.5px] font-medium text-[#475569]">{{ t.result.lonLabel }}</span>
            <input
              v-model="lonInput"
              type="text"
              inputmode="decimal"
              placeholder="124.000300"
              class="h-10 w-full rounded-[8px] border border-[#d1d5db] bg-white px-2.5 font-mono-num text-[16px] text-[#0f172a] transition-colors focus:border-[#0f172a] sm:h-9 sm:text-[13px]"
            />
          </label>
        </div>

        <div class="grid grid-cols-[1fr_auto] gap-2">
          <button type="submit" class="btn-t btn-t--primary">
            {{ t.result.checkBtn }}
          </button>
          <button
            type="button"
            class="btn-t btn-t--secondary"
            :disabled="gpsBusy"
            @click="triggerGps"
            :title="t.result.gpsTitle"
          >
            {{ gpsBusy ? t.result.gpsBusy : t.result.gpsBtn }}
          </button>
        </div>

        <p v-if="formError" class="text-[12.5px] text-[#991b1b]">{{ formError }}</p>
      </form>

      <p v-if="initNote" class="mt-3 border-l-2 border-[#b27b09] pl-3 text-[12px] leading-snug text-[#78350f]">
        {{ initNote }}
      </p>
    </div>

    <!-- Evaluation Output -->
    <div class="min-h-0 flex-1 p-3.5 pb-[calc(1.25rem+env(safe-area-inset-bottom,0px))] sm:p-5 lg:overflow-y-auto lg:overscroll-contain lg:py-4 lg:pb-4 print-only-card">
      <!-- Formal Print-Only Report Header (hidden on screen, crisp single-page letter on print/PDF) -->
      <div class="mb-6 hidden border-b-2 border-[#0f172a] pb-4 print:block">
        <p class="text-[11px] font-medium uppercase tracking-[0.06em] text-[#64748b]">
          {{ isEn ? 'Indicative Site Suitability Summary' : 'Ringkasan Pengecekan Kelayakan Lokasi (Indikatif)' }}
        </p>
        <h1 class="mt-1 text-[20px] font-semibold tracking-[-0.02em] text-[#0f172a]">
          {{ t.brandTitle }}
        </h1>
        <p class="mt-0.5 text-[12px] text-[#475569]">
          {{ t.subtitle }} · {{ isEn ? 'Printed' : 'Dicetak' }}: {{ printDate }}
        </p>
      </div>

      <div v-if="!result" class="flex h-full flex-col justify-center py-8 text-center">
        <p class="text-[14.5px] font-medium text-[#0f172a]">{{ t.result.emptyTitle }}</p>
        <p class="mt-1.5 text-[13px] leading-relaxed text-[#64748b]">
          {{ t.result.emptyDesc }}
        </p>
      </div>

      <div v-else class="space-y-4">
        <div>
          <p class="font-mono-num text-[12px] text-[#64748b]">
            {{ result.lat.toFixed(6) }}, {{ result.lon.toFixed(6) }}
          </p>
          <h3 class="mt-0.5 text-[21px] font-semibold leading-tight tracking-[-0.025em] text-[#0f172a]">
            {{ result.found && result.zone ? `${t.map.villagePrefix} ${result.zone.nama_desa}` : t.result.outsideTitle }}
          </h3>
        </div>

        <!-- Status indicator (square legend swatch matching map, zero dot/box clutter) -->
        <div v-if="result.found && result.zone" class="space-y-0.5">
          <div class="flex items-center gap-2">
            <span class="h-2.5 w-2.5 shrink-0 rounded-[2px]" :class="tierStyle.bar" />
            <span class="text-[14px] font-semibold" :class="tierStyle.text">
              {{ trTier(result.zone.tingkat_kendali) }}
            </span>
          </div>
          <p class="pl-[18px] text-[12.5px] text-[#64748b]">
            {{ trPp21(result.zone.kategori_pp21) }} · <span class="font-mono-num text-[#334155]">{{ result.zone.id_zona }}</span>
          </p>
        </div>

        <p v-else class="text-[13px] leading-relaxed text-[#475569]">
          {{ t.result.outsideDesc }}
          <span class="font-mono-num font-medium text-[#0f172a]">{{ formatDistance(result.nearest_border_distance_m) }}</span>.
        </p>

        <!-- Print-Only Crisp Vector Locator Map (full 26 villages + exact crosshair pin!) -->
        <div v-if="geojson" class="hidden pt-1 print:block">
          <PrintMiniMap
            :geojson="geojson"
            :lat="result.lat"
            :lon="result.lon"
            :selected-zone-id="result.zone?.id_zona ?? null"
          />
        </div>

        <!-- Clean hairline key-value rows -->
        <dl v-if="result.found && result.zone" class="divide-y divide-[#e5e7eb] border-y border-[#e5e7eb] text-[13px]">
          <div class="flex justify-between gap-4 py-2">
            <dt class="text-[#64748b]">{{ t.result.planBasis }}</dt>
            <dd class="text-right font-medium text-[#0f172a]">{{ result.zone.basis_rencana }}</dd>
          </div>
          <div class="flex justify-between gap-4 py-2">
            <dt class="text-[#64748b]">{{ t.result.sklLabel }}</dt>
            <dd class="text-right font-medium text-[#0f172a]">{{ t.result.sklClassPrefix }} {{ trSkl(result.zone.kelas_skl) }}</dd>
          </div>
          <div class="flex justify-between gap-4 py-2">
            <dt class="text-[#64748b]">{{ t.result.constraintLabel }}</dt>
            <dd class="text-right font-medium text-[#0f172a]">{{ trConstraint(result.zone.kendala_mutlak) }}</dd>
          </div>
          <div class="flex justify-between gap-4 py-2">
            <dt class="text-[#64748b]">{{ t.result.alignmentLabel }}</dt>
            <dd class="text-right font-medium text-[#0f172a]">{{ trAlignment(result.zone.status_keselarasan) }}</dd>
          </div>
        </dl>

        <!-- Policy guidance -->
        <div v-if="result.found && result.zone">
          <p class="mb-1 text-[12px] font-medium text-[#64748b]">{{ t.result.instrumentHeading }}</p>
          <p class="text-[13px] leading-[1.55] text-[#1e293b]">
            {{ trInstrument(result.zone.tingkat_kendali, result.zone.arahan_instrumen) }}
          </p>
        </div>

        <!-- Spatial distances (clean 3-column strip, no jargon suffix) -->
        <div class="border-t border-[#e5e7eb] pt-3">
          <p class="mb-2 text-[12px] font-medium text-[#64748b]">
            {{ t.result.distanceHeading.replace(/\s*\(WASM\)/i, '') }}
          </p>
          <div class="grid grid-cols-3 divide-x divide-[#e5e7eb]">
            <div class="min-w-0 pr-2">
              <p class="truncate font-mono-num text-[13.5px] font-semibold text-[#0f172a] sm:text-[14px]">
                {{ formatDistance(result.nearest_border_distance_m) }}
              </p>
              <p class="mt-0.5 text-[11px] text-[#64748b] sm:text-[11.5px]">{{ t.result.distBorder }}</p>
            </div>
            <div class="min-w-0 px-2 sm:px-3">
              <p class="truncate font-mono-num text-[13.5px] font-semibold text-[#0f172a] sm:text-[14px]">
                {{ formatDistance(result.nearest_coastal_distance_m) }}
              </p>
              <p class="mt-0.5 text-[11px] text-[#64748b] sm:text-[11.5px]">{{ t.result.distCoast }}</p>
            </div>
            <div class="min-w-0 pl-2 sm:pl-3">
              <p class="truncate font-mono-num text-[13.5px] font-semibold text-[#0f172a] sm:text-[14px]">
                {{ formatDistance(result.nearest_river_distance_m) }}
              </p>
              <p class="mt-0.5 text-[11px] text-[#64748b] sm:text-[11.5px]">{{ t.result.distRiver }}</p>
            </div>
          </div>
        </div>

        <!-- Short scannable disclaimer -->
        <p class="text-[11.5px] leading-relaxed text-[#64748b]">
          {{ t.result.disclaimerBody }}
        </p>

        <!-- Quiet footer with single subtle engine readout + Print -->
        <div class="flex items-center justify-between gap-3 border-t border-[#e5e7eb] pt-3 no-print">
          <span class="truncate font-mono-num text-[11.5px] text-[#64748b]" :title="result.engine">
            {{ wasmActive ? 'Rust WASM' : 'JS' }}<template v-if="result.elapsed_ms !== undefined"> · {{ result.elapsed_ms.toFixed(2) }} ms</template>
          </span>
          <button
            type="button"
            class="btn-t btn-t--secondary btn-t--compact shrink-0"
            @click="printSummary"
          >
            {{ t.result.printBtn }}
          </button>
        </div>
      </div>
    </div>
  </aside>
</template>

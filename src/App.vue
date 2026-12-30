<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue';
import type {
  BasemapMode,
  CheckLocationResult,
  LayerVisibility,
  SummaryDocument,
  VillageSummary,
  ZoneFeatureCollection,
} from './types/spatial';
import { useWasmSpatial } from './composables/useWasmSpatial';
import { useI18n } from './composables/useI18n';
import MapCanvas from './components/MapCanvas.vue';
import ResultCard from './components/ResultCard.vue';
import VillageDashboard from './components/VillageDashboard.vue';
import MethodologyPanel from './components/MethodologyPanel.vue';
import BenchmarkPanel from './components/BenchmarkPanel.vue';
import FutureWorkPanel from './components/FutureWorkPanel.vue';
import DataSourcesPanel from './components/DataSourcesPanel.vue';
import AboutTestingPanel from './components/AboutTestingPanel.vue';

type ActiveTab = 'map' | 'villages' | 'data' | 'methodology' | 'benchmark' | 'future' | 'about';

const { locale, t, setLocale } = useI18n();
const activeTab = ref<ActiveTab>('map');
const mapRef = ref<InstanceType<typeof MapCanvas> | null>(null);
const mainRef = ref<HTMLElement | null>(null);
const navRef = ref<HTMLElement | null>(null);
const navCanScrollLeft = ref(false);
const navCanScrollRight = ref(false);

const geojson = ref<ZoneFeatureCollection | null>(null);
const villageBoundaries = ref<GeoJSON.FeatureCollection | null>(null);
const osmRoads = ref<GeoJSON.FeatureCollection | null>(null);
const osmWaterways = ref<GeoJSON.FeatureCollection | null>(null);
const summary = ref<SummaryDocument | null>(null);
const loading = ref(true);
const loadError = ref<string | null>(null);

const layers = ref<LayerVisibility>({
  zones: true,
  villages: false,
  planBasis: false,
  skl: false,
  hydro: false,
});
const opacity = ref(0.46);
const basemap = ref<BasemapMode>('satellite');

const selectedPoint = ref<{ lat: number; lon: number } | null>(null);
const checkResult = ref<CheckLocationResult | null>(null);

const spatial = useWasmSpatial();

const isPrototype = computed(
  () =>
    geojson.value?.metadata?.data_status === 'PROTOTIPE_INDIKATIF_PRA_GEE' ||
    geojson.value?.metadata?.data_status === 'ANALISIS_RIIL_DEM_OSM_ERA5',
);

const tabs = computed<{ id: ActiveTab; label: string }[]>(() => [
  { id: 'map', label: t.value.tabs.map },
  { id: 'villages', label: t.value.tabs.villages },
  { id: 'data', label: t.value.tabs.data },
  { id: 'methodology', label: t.value.tabs.methodology },
  { id: 'benchmark', label: t.value.tabs.benchmark },
  { id: 'future', label: t.value.tabs.future },
  { id: 'about', label: t.value.tabs.about },
]);

function evaluatePoint(lat: number, lon: number) {
  selectedPoint.value = { lat, lon };
  if (!spatial.ready.value) return;
  checkResult.value = spatial.checkLocation(lat, lon);
}

async function handleZoomVillage(village: VillageSummary) {
  activeTab.value = 'map';
  await nextTick();
  mapRef.value?.invalidate();
  mapRef.value?.fitToVillage(village);
  evaluatePoint(village.centroid[0], village.centroid[1]);
}

function updateNavScrollHints() {
  const el = navRef.value;
  if (!el) return;
  navCanScrollLeft.value = el.scrollLeft > 4;
  navCanScrollRight.value = el.scrollLeft + el.clientWidth < el.scrollWidth - 4;
}

async function switchTab(tab: ActiveTab) {
  activeTab.value = tab;
  if (mainRef.value) mainRef.value.scrollTop = 0;
  await nextTick();
  const activeBtn = navRef.value?.querySelector<HTMLButtonElement>('[aria-current="page"]');
  activeBtn?.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
  updateNavScrollHints();
  if (tab === 'map') {
    mapRef.value?.invalidate();
  }
}

onMounted(async () => {
  await nextTick();
  updateNavScrollHints();
  window.addEventListener('resize', updateNavScrollHints);
  try {
    const [gjRes, smRes, bRes, rdRes, wtRes] = await Promise.all([
      fetch('/data/zona_pengendalian_lolak.geojson'),
      fetch('/data/ringkasan_26_desa.json'),
      fetch('/data/batas_26_desa_lolak.geojson'),
      fetch('/data/osm_roads_lolak.geojson'),
      fetch('/data/osm_waterways_lolak.geojson'),
    ]);
    if (!gjRes.ok) throw new Error(`HTTP ${gjRes.status}: zona_pengendalian_lolak.geojson`);
    if (!smRes.ok) throw new Error(`HTTP ${smRes.status}: ringkasan_26_desa.json`);

    const gjText = await gjRes.text();
    const gjData = JSON.parse(gjText) as ZoneFeatureCollection;
    const smData = (await smRes.json()) as SummaryDocument;

    geojson.value = gjData;
    summary.value = smData;
    if (bRes.ok) villageBoundaries.value = (await bRes.json()) as GeoJSON.FeatureCollection;
    if (rdRes.ok) osmRoads.value = (await rdRes.json()) as GeoJSON.FeatureCollection;
    if (wtRes.ok) osmWaterways.value = (await wtRes.json()) as GeoJSON.FeatureCollection;

    await spatial.init(gjText, gjData);
    evaluatePoint(0.85293, 124.02849);
  } catch (err) {
    loadError.value = err instanceof Error ? err.message : 'Unable to load spatial dataset.';
  } finally {
    loading.value = false;
    await nextTick();
    updateNavScrollHints();
  }
});

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateNavScrollHints);
});
</script>

<template>
  <div class="app-shell flex h-[100dvh] flex-col overflow-hidden bg-[#fafaf9] text-[#0f172a]">
    <!-- Skip link for keyboard navigation -->
    <a
      href="#main-content"
      class="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-[1000] focus:rounded-full focus:bg-[#0f172a] focus:px-4 focus:py-2 focus:text-sm focus:font-medium focus:text-white"
    >
      {{ locale === 'en' ? 'Skip to content' : 'Langsung ke konten' }}
    </a>

    <!-- Clean solid header with flush bottom underline tabs (no logo box, locked outside scroll) -->
    <header class="safe-top relative z-[600] shrink-0 border-b border-[#e2eaf4] bg-white no-print">
      <div class="mx-auto flex flex-wrap items-center justify-between gap-x-4 px-3.5 sm:gap-x-8 sm:px-6 lg:h-[58px] lg:flex-nowrap">
        <!-- Clean typographic brand title (no icon box) -->
        <div class="min-w-0 flex-1 py-2.5 lg:flex-none lg:py-0">
          <span class="block truncate whitespace-nowrap text-[14.5px] font-semibold leading-tight tracking-[-0.02em] text-[#0f172a] sm:text-[15.5px]">
            {{ t.brandTitle }}
          </span>
          <span class="hidden whitespace-nowrap text-[11.5px] leading-tight text-[#64748b] sm:inline">
            {{ t.subtitle }}
          </span>
        </div>

        <!-- Subtle status text + compact ID/EN segmented switch -->
        <div class="flex shrink-0 items-center gap-3 py-2 lg:order-3 lg:py-0">
          <span
            class="hidden whitespace-nowrap text-[11.5px] text-[#64748b] 2xl:inline"
            :title="spatial.engineLabel.value"
          >
            {{ spatial.wasmActive.value ? t.wasmActive : t.jsFallback }}
            <template v-if="isPrototype"> · {{ t.protoBadge }}</template>
          </span>

          <div
            class="flex items-center rounded-[8px] bg-[#f1f5f9] p-0.5"
            role="group"
            aria-label="Language switcher"
          >
            <button
              type="button"
              class="min-h-[30px] rounded-[6px] px-2.5 text-[12px] font-semibold transition-[background-color,color,box-shadow] duration-150 sm:min-h-[26px]"
              :class="locale === 'id' ? 'bg-white text-[#0f172a] shadow-[0_1px_2px_rgba(15,23,42,0.08)]' : 'text-[#64748b] hover:text-[#0f172a]'"
              @click="setLocale('id')"
            >
              ID
            </button>
            <button
              type="button"
              class="min-h-[30px] rounded-[6px] px-2.5 text-[12px] font-semibold transition-[background-color,color,box-shadow] duration-150 sm:min-h-[26px]"
              :class="locale === 'en' ? 'bg-white text-[#0f172a] shadow-[0_1px_2px_rgba(15,23,42,0.08)]' : 'text-[#64748b] hover:text-[#0f172a]'"
              @click="setLocale('en')"
            >
              EN
            </button>
          </div>
        </div>

        <!-- Minimal underline navigation tabs with subtle edge scroll hints on mobile -->
        <div class="relative order-3 w-full border-t border-[#eef2f6] lg:order-2 lg:h-full lg:w-auto lg:border-t-0">
          <div
            v-show="navCanScrollLeft"
            class="pointer-events-none absolute inset-y-0 left-0 z-10 w-6 bg-gradient-to-r from-white to-transparent lg:hidden"
            aria-hidden="true"
          />
          <nav
            ref="navRef"
            class="no-scrollbar flex w-full items-center gap-4 overflow-x-auto pr-6 sm:gap-5 lg:h-full lg:w-auto lg:gap-6 lg:pr-0"
            :aria-label="locale === 'en' ? 'Main navigation' : 'Navigasi utama'"
            @scroll.passive="updateNavScrollHints"
          >
            <button
              v-for="tab in tabs"
              :key="tab.id"
              type="button"
              class="nav-tab shrink-0 text-[13px] sm:text-[13.5px]"
              :aria-current="activeTab === tab.id ? 'page' : undefined"
              @click="switchTab(tab.id)"
            >
              {{ tab.label }}
            </button>
          </nav>
          <div
            v-show="navCanScrollRight"
            class="pointer-events-none absolute inset-y-0 right-0 z-10 w-9 bg-gradient-to-l from-white via-white/85 to-transparent lg:hidden"
            aria-hidden="true"
          />
        </div>
      </div>
    </header>

    <!-- Loading / Error -->
    <div v-if="loading" class="flex flex-1 items-center justify-center p-8 text-[14px] text-[#5c5c5c]">
      {{ t.loadingText }}
    </div>

    <div
      v-else-if="loadError"
      class="mx-auto my-16 max-w-md rounded-[6px] border border-[#e9c0bd] bg-[#fceceb] p-6 text-[14px] text-[#7a201a]"
    >
      <p class="font-semibold">{{ t.loadErrorTitle }}</p>
      <p class="mt-1.5 text-[13px]">{{ loadError }}</p>
    </div>

    <!-- Main Workspace (only this region scrolls; zero overscroll bounce) -->
    <main ref="mainRef" v-else id="main-content" class="flex min-h-0 flex-1 flex-col overflow-y-auto overscroll-contain">
      <!-- Tab 1: Split Map & Site Check (map stays fixed while panel scrolls on ALL screen sizes) -->
      <div
        v-show="activeTab === 'map'"
        class="print-report-shell flex h-full min-h-0 flex-1 flex-col overflow-hidden lg:grid lg:grid-cols-[1fr_400px]"
      >
        <div class="no-print h-[42dvh] min-h-[230px] shrink-0 sm:h-[46dvh] sm:min-h-[290px] lg:h-full lg:min-h-0">
          <MapCanvas
            ref="mapRef"
            :geojson="geojson"
            :village-boundaries="villageBoundaries"
            :osm-roads="osmRoads"
            :osm-waterways="osmWaterways"
            :villages="summary?.desa ?? []"
            :layers="layers"
            :opacity="opacity"
            :basemap="basemap"
            :selected-point="selectedPoint"
            :selected-zone-id="checkResult?.zone?.id_zona ?? null"
            @map-click="evaluatePoint"
            @update:layers="layers = $event"
            @update:opacity="opacity = $event"
            @update:basemap="basemap = $event"
          />
        </div>

        <ResultCard
          :result="checkResult"
          :geojson="geojson"
          :engine-label="spatial.engineLabel.value"
          :wasm-active="spatial.wasmActive.value"
          :init-note="spatial.initNote.value"
          :is-prototype="isPrototype"
          @check-coords="evaluatePoint"
        />
      </div>

      <!-- Tab 2: 26-Village Summary -->
      <div v-if="activeTab === 'villages'" key="villages" class="sky-canvas editorial-panel safe-bottom flex-1">
        <VillageDashboard :summary="summary" @zoom-village="handleZoomVillage" />
      </div>

      <!-- Tab 3: Data & Sources Cross-Check -->
      <div v-if="activeTab === 'data'" key="data" class="sky-canvas editorial-panel safe-bottom flex-1">
        <DataSourcesPanel
          :geojson="geojson"
          :village-boundaries="villageBoundaries"
          :osm-roads="osmRoads"
          :osm-waterways="osmWaterways"
          :summary="summary"
        />
      </div>

      <!-- Tab 4: Methodology -->
      <div v-if="activeTab === 'methodology'" key="methodology" class="sky-canvas editorial-panel safe-bottom flex-1">
        <MethodologyPanel :summary="summary" />
      </div>

      <!-- Tab 5: WASM Benchmark -->
      <div v-if="activeTab === 'benchmark'" key="benchmark" class="sky-canvas editorial-panel safe-bottom flex-1">
        <BenchmarkPanel
          :wasm-active="spatial.wasmActive.value"
          :engine-label="spatial.engineLabel.value"
          :zone-count="spatial.zoneCount.value"
          :run-batch="spatial.runBatchBenchmark"
        />
      </div>

      <!-- Tab 6: Future Research Recommendations -->
      <div v-if="activeTab === 'future'" key="future" class="sky-canvas editorial-panel safe-bottom flex-1">
        <FutureWorkPanel />
      </div>

      <!-- Tab 7: About, Testing & Tech Stack -->
      <div v-if="activeTab === 'about'" key="about" class="sky-canvas editorial-panel safe-bottom flex-1">
        <AboutTestingPanel
          :summary="summary"
          :wasm-active="spatial.wasmActive.value"
          :zone-count="spatial.zoneCount.value"
          @open-benchmark="switchTab('benchmark')"
        />
      </div>
    </main>
  </div>
</template>

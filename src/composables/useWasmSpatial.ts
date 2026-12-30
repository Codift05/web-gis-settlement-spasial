import { computed, ref } from 'vue';
import type {
  BatchBenchmarkSummary,
  CheckLocationResult,
  ZoneFeatureCollection,
} from '../types/spatial';
import { JsSpatialEngine } from './useJsSpatial';
import { useI18n } from './useI18n';

interface WasmBindings {
  default: () => Promise<unknown>;
  load_geojson: (geojsonStr: string) => number;
  check_location: (lat: number, lon: number) => CheckLocationResult;
  batch_check_locations: (coords: Float64Array) => BatchBenchmarkSummary;
  loaded_zone_count: () => number;
}

export function useWasmSpatial() {
  const { t } = useI18n();
  const ready = ref(false);
  const wasmActive = ref(false);
  const zoneCount = ref(0);
  const fallbackReason = ref(false);

  const engineLabel = computed(() => {
    if (!ready.value) return t.value.result.engineLoading;
    if (wasmActive.value) return 'Rust WASM (geo 0.28)';
    return t.value.result.engineJsFallback;
  });

  const initNote = computed(() =>
    fallbackReason.value ? t.value.result.wasmFallbackNote : null,
  );

  let wasmMod: WasmBindings | null = null;
  const jsEngine = new JsSpatialEngine();

  async function init(geojsonText: string, geojsonData: ZoneFeatureCollection) {
    jsEngine.loadGeoJson(geojsonData);

    // Muat paket Rust WASM hasil `wasm-pack build --target web --out-dir ../src/wasm`
    // Jika paket belum dikompilasi di lingkungan lokal, otomatis gunakan fallback JS murni.
    try {
      const mod = (await import(/* @vite-ignore */ '../wasm/rust_spatial.js')) as unknown as WasmBindings;
      await mod.default();
      const loaded = mod.load_geojson(geojsonText);
      wasmMod = mod;
      wasmActive.value = true;
      zoneCount.value = loaded;
      fallbackReason.value = false;
    } catch {
      wasmMod = null;
      wasmActive.value = false;
      zoneCount.value = geojsonData.features.length;
      fallbackReason.value = true;
    } finally {
      ready.value = true;
    }
  }

  function checkLocation(lat: number, lon: number): CheckLocationResult {
    const t0 = performance.now();
    if (wasmMod && wasmActive.value) {
      const res = wasmMod.check_location(lat, lon);
      return {
        ...res,
        elapsed_ms: performance.now() - t0,
      };
    }
    return jsEngine.checkLocation(lat, lon);
  }

  function runBatchBenchmark(coords: Float64Array): {
    wasm_ms: number | null;
    wasm_hits: number | null;
    js_ms: number;
    js_hits: number;
  } {
    let wasmMs: number | null = null;
    let wasmHits: number | null = null;

    if (wasmMod && wasmActive.value) {
      const t0 = performance.now();
      const wRes = wasmMod.batch_check_locations(coords);
      wasmMs = performance.now() - t0;
      wasmHits = wRes.hit_count;
    }

    const t1 = performance.now();
    const jRes = jsEngine.batchCheckLocations(coords);
    const jsMs = performance.now() - t1;

    return {
      wasm_ms: wasmMs,
      wasm_hits: wasmHits,
      js_ms: jsMs,
      js_hits: jRes.hit_count,
    };
  }

  return {
    ready,
    wasmActive,
    engineLabel,
    zoneCount,
    initNote,
    init,
    checkLocation,
    runBatchBenchmark,
  };
}

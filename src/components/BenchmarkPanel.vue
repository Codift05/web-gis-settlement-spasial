<script setup lang="ts">
import { computed, ref } from 'vue';
import type { BenchmarkRow } from '../types/spatial';
import { useI18n } from '../composables/useI18n';

const props = defineProps<{
  wasmActive: boolean;
  engineLabel: string;
  zoneCount: number;
  runBatch: (coords: Float64Array) => {
    wasm_ms: number | null;
    wasm_hits: number | null;
    js_ms: number;
    js_hits: number;
  };
}>();

const { locale, t } = useI18n();
const running = ref(false);
const rows = ref<BenchmarkRow[]>([]);
const copied = ref(false);

function seededRandom(seed: number) {
  let a = seed;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let tVal = Math.imul(a ^ (a >>> 15), 1 | a);
    tVal = (tVal + Math.imul(tVal ^ (tVal >>> 7), 61 | tVal)) ^ tVal;
    return ((tVal ^ (tVal >>> 14)) >>> 0) / 4294967296;
  };
}

function generatePoints(count: number): Float64Array {
  const rng = seededRandom(20260000 + count);
  const arr = new Float64Array(count * 2);
  for (let i = 0; i < count; i++) {
    arr[i * 2] = 0.71 + rng() * 0.2;
    arr[i * 2 + 1] = 123.86 + rng() * 0.27;
  }
  return arr;
}

function runSuite() {
  running.value = true;
  copied.value = false;
  const sizes = [100, 1000, 5000];
  const out: BenchmarkRow[] = [];

  setTimeout(() => {
    for (const q of sizes) {
      const coords = generatePoints(q);
      const res = props.runBatch(coords);
      out.push({
        queries: q,
        wasm_ms: res.wasm_ms,
        js_ms: res.js_ms,
        wasm_hits: res.wasm_hits,
        js_hits: res.js_hits,
        speedup: res.wasm_ms && res.wasm_ms > 0 ? res.js_ms / res.wasm_ms : null,
      });
    }
    rows.value = out;
    running.value = false;
  }, 20);
}

const markdownTable = computed(() => {
  if (!rows.value.length) return '';
  const lines = [t.value.benchmark.mdHeaders, '| ---: | ---: | ---: | ---: | :--- |'];
  for (const r of rows.value) {
    const w = r.wasm_ms !== null ? r.wasm_ms.toFixed(3) : 'N/A';
    const sp = r.speedup !== null ? `${r.speedup.toFixed(2)}x` : 'N/A';
    const match =
      r.wasm_hits === null
        ? t.value.benchmark.jsOnlyLabel
        : r.wasm_hits === r.js_hits
          ? `${t.value.benchmark.matchIdentical} (${r.js_hits})`
          : `${t.value.benchmark.matchDiff} (${r.wasm_hits} vs ${r.js_hits})`;
    lines.push(`| ${r.queries} | ${w} | ${r.js_ms.toFixed(3)} | ${sp} | ${match} |`);
  }
  return lines.join('\n');
});

async function copyMarkdown() {
  if (!markdownTable.value) return;
  try {
    await navigator.clipboard.writeText(markdownTable.value);
    copied.value = true;
    setTimeout(() => (copied.value = false), 2000);
  } catch {
    copied.value = false;
  }
}
</script>

<template>
  <article class="mx-auto max-w-[1280px] px-4 py-7 sm:px-6 sm:py-10 lg:px-8">
    <!-- Unified Editorial Header -->
    <header class="border-b border-[#0f172a] pb-6 sm:pb-7">
      <h1 class="text-[26px] font-semibold leading-[1.14] tracking-[-0.03em] text-[#0f172a] sm:text-[38px]" style="text-wrap: balance">
        {{ t.benchmark.title }}
      </h1>
      <p class="mt-2.5 max-w-[66ch] text-[14.5px] leading-[1.6] text-[#475569] sm:mt-3 sm:text-[15.5px]" style="text-wrap: pretty">
        {{ t.benchmark.subtitlePrefix }} <strong class="font-semibold text-[#0f172a]">{{ zoneCount }} {{ t.benchmark.subtitlePolys }}</strong>
        {{ t.benchmark.subtitleMid }} <strong class="font-semibold text-[#0f172a]">Rust WASM (geo 0.28)</strong> {{ t.benchmark.subtitleAnd }}
        <strong class="font-semibold text-[#0f172a]">JavaScript (Ray-Casting)</strong> {{ t.benchmark.subtitleEnd }}
      </p>
    </header>

    <!-- Action Bar (flat hairline, zero nested card box) -->
    <div class="editorial-stagger-1 flex flex-col justify-between gap-4 border-b border-[#e5e7eb] py-6 sm:flex-row sm:items-center">
      <div>
        <p class="text-[14px] font-semibold text-[#0f172a]">{{ t.benchmark.statusLabel }}: {{ engineLabel }}</p>
        <p class="mt-0.5 text-[13px] text-[#64748b]">
          <template v-if="wasmActive">{{ t.benchmark.wasmReadyDesc }}</template>
          <template v-else>
            {{ t.benchmark.wasmMissingDesc }} <span class="font-semibold text-[#0f172a]">npm run wasm:build</span>.
          </template>
        </p>
      </div>

      <div class="flex flex-col gap-2 sm:flex-row sm:flex-wrap">
        <button
          v-if="rows.length"
          type="button"
          class="btn-t btn-t--secondary w-full sm:w-auto"
          @click="copyMarkdown"
        >
          {{ copied ? t.benchmark.copied : t.benchmark.copyBtn }}
        </button>
        <button
          type="button"
          class="btn-t btn-t--primary w-full sm:w-auto"
          :disabled="running"
          @click="runSuite"
        >
          {{ running ? t.benchmark.runningBtn : t.benchmark.runBtn }}
        </button>
      </div>
    </div>

    <div v-if="rows.length" class="editorial-stagger-2 mt-10 space-y-10">
      <!-- Visual animated comparison bars -->
      <div class="grid gap-6 sm:grid-cols-3">
        <div v-for="r in rows" :key="`bar-${r.queries}`" class="space-y-2.5 border-t border-[#e5e7eb] pt-4">
          <p class="font-mono-num text-[13px] font-semibold text-[#0f172a]">
            {{ r.queries.toLocaleString(locale === 'en' ? 'en-US' : 'id-ID') }} {{ locale === 'en' ? 'queries' : 'kueri' }}
          </p>
          <div class="space-y-1.5">
            <div>
              <div class="mb-0.5 flex justify-between text-[11.5px] text-[#64748b]">
                <span>Rust WASM</span>
                <span class="font-mono-num font-semibold text-[#0f172a]">{{ r.wasm_ms !== null ? `${r.wasm_ms.toFixed(3)} ms` : '—' }}</span>
              </div>
              <div class="h-2 w-full bg-[#f1f5f9]">
                <div
                  class="bar-grow h-full bg-[#0f172a]"
                  :style="{ width: `${r.wasm_ms !== null ? Math.max((r.wasm_ms / Math.max(...rows.map((x) => Math.max(x.wasm_ms ?? 0, x.js_ms, 0.01)))) * 100, 4) : 0}%` }"
                />
              </div>
            </div>
            <div>
              <div class="mb-0.5 flex justify-between text-[11.5px] text-[#64748b]">
                <span>JavaScript</span>
                <span class="font-mono-num font-medium text-[#475569]">{{ r.js_ms.toFixed(3) }} ms</span>
              </div>
              <div class="h-2 w-full bg-[#f1f5f9]">
                <div
                  class="bar-grow h-full bg-[#94a3b8]"
                  :style="{ width: `${Math.max((r.js_ms / Math.max(...rows.map((x) => Math.max(x.wasm_ms ?? 0, x.js_ms, 0.01)))) * 100, 4)}%` }"
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Economist hairline results table -->
      <p class="mb-2 text-[11.5px] text-[#64748b] md:hidden">
        {{ locale === 'en' ? 'Swipe table horizontally →' : 'Geser tabel ke samping →' }}
      </p>
      <div class="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
        <table class="w-full min-w-[600px] border-collapse border-y border-[#0f172a] text-left text-[13.5px]">
          <thead>
            <tr class="border-b border-[#cbd5e1] text-[12px] font-medium text-[#64748b]">
              <th class="py-2.5 pr-4">{{ t.benchmark.colQueries }}</th>
              <th class="py-2.5 pr-4 text-right">{{ t.benchmark.colWasm }}</th>
              <th class="py-2.5 pr-4 text-right">{{ t.benchmark.colJs }}</th>
              <th class="py-2.5 pr-4 text-right">{{ t.benchmark.colRatio }}</th>
              <th class="py-2.5">{{ t.benchmark.colMatch }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-[#e5e7eb]">
            <tr v-for="r in rows" :key="r.queries" class="transition-colors hover:bg-[#f4f4f2]/60">
              <td class="whitespace-nowrap py-3 pr-4 font-mono-num font-semibold text-[#0f172a]">
                {{ r.queries.toLocaleString(locale === 'en' ? 'en-US' : 'id-ID') }}
              </td>
              <td class="py-3 pr-4 text-right font-mono-num font-medium text-[#0f172a]">
                {{ r.wasm_ms !== null ? r.wasm_ms.toFixed(3) : '—' }}
              </td>
              <td class="py-3 pr-4 text-right font-mono-num text-[#475569]">{{ r.js_ms.toFixed(3) }}</td>
              <td class="py-3 pr-4 text-right font-mono-num font-semibold text-[#0f172a]">
                {{ r.speedup !== null ? `${r.speedup.toFixed(2)}×` : '—' }}
              </td>
              <td class="py-3 text-[#334155]">
                <template v-if="r.wasm_hits === null">{{ t.benchmark.jsOnlyLabel }} ({{ r.js_hits }} hit)</template>
                <template v-else-if="r.wasm_hits === r.js_hits">
                  <span class="font-semibold text-[#166534]">{{ t.benchmark.matchIdentical }}</span> ({{ r.js_hits }} / {{ r.queries }})
                </template>
                <template v-else>
                  {{ t.benchmark.matchDiff }} (WASM {{ r.wasm_hits }} vs JS {{ r.js_hits }})
                </template>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div
      v-else
      class="editorial-stagger-2 py-16 text-center text-[14px] text-[#64748b]"
    >
      {{ t.benchmark.emptyText }}
    </div>
  </article>
</template>

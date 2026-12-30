<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import type { BasemapMode, LayerVisibility } from '../types/spatial';
import { useI18n } from '../composables/useI18n';

const props = defineProps<{
  layers: LayerVisibility;
  opacity: number;
  basemap: BasemapMode;
}>();

const emit = defineEmits<{
  (e: 'update:layers', val: LayerVisibility): void;
  (e: 'update:opacity', val: number): void;
  (e: 'update:basemap', val: BasemapMode): void;
}>();

const { isEn, t } = useI18n();
const open = ref(false);
const rootRef = ref<HTMLElement | null>(null);

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && open.value) open.value = false;
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown);
});

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleKeydown);
});

const basemapOptions = computed<{ id: BasemapMode; label: string }[]>(() => [
  { id: 'satellite', label: t.value.layer.satellite },
  { id: 'topo', label: t.value.layer.topo },
  { id: 'positron', label: t.value.layer.positron },
  { id: 'dark', label: t.value.layer.dark },
  { id: 'osm', label: t.value.layer.osm },
]);

function toggleLayer(key: keyof LayerVisibility) {
  const next: LayerVisibility = { ...props.layers };
  if (key === 'zones' || key === 'planBasis' || key === 'skl') {
    const enabling = !next[key];
    if (enabling) {
      next.zones = key === 'zones';
      next.planBasis = key === 'planBasis';
      next.skl = key === 'skl';
    } else {
      next[key] = false;
    }
  } else {
    next[key] = !next[key];
  }
  emit('update:layers', next);
}

function onOpacityInput(event: Event) {
  const target = event.target as HTMLInputElement;
  emit('update:opacity', Number(target.value));
}
</script>

<template>
  <div ref="rootRef" class="relative z-[500] no-print">
    <button
      type="button"
      class="btn-t btn-t--compact whitespace-nowrap border border-[#e5e7eb] bg-white text-[#0f172a] shadow-[0_2px_8px_rgba(15,23,42,0.06)] hover:bg-[#f8fafc]"
      @click="open = !open"
      :aria-expanded="open"
    >
      <svg class="h-3.5 w-3.5 shrink-0 text-[#5c5c5c]" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
        <path d="M8 2L14 5.2L8 8.4L2 5.2L8 2Z" stroke-linejoin="round" />
        <path d="M2 8.2L8 11.4L14 8.2" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M2 11.2L8 14.4L14 11.2" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
      <span>{{ t.layer.button }}</span>
    </button>

    <!-- Desktop anchored popover (positioned absolute so it NEVER shifts trigger or Zoom Full) -->
    <div
      v-if="open"
      class="absolute right-0 top-full z-[600] mt-2 hidden max-h-[calc(100dvh-170px)] w-72 overflow-y-auto overscroll-contain rounded-[14px] border border-[#e5e7eb] bg-white/98 p-4 shadow-[0_10px_30px_rgba(15,23,42,0.12)] backdrop-blur-md sm:block"
    >
      <div class="mb-4">
        <div class="mb-2 flex items-center justify-between">
          <p class="text-[12.5px] font-semibold text-[#475569]">{{ t.layer.basemap }}</p>
          <button
            type="button"
            class="flex h-6 w-6 items-center justify-center rounded-[6px] text-[#64748b] hover:bg-[#f1f5f9] hover:text-[#0f172a]"
            :aria-label="isEn ? 'Close layer panel' : 'Tutup panel layer'"
            @click="open = false"
          >
            <svg class="h-3.5 w-3.5" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
              <path d="M4 4l8 8M12 4l-8 8" stroke-linecap="round" />
            </svg>
          </button>
        </div>
        <div class="grid grid-cols-2 gap-1.5">
          <button
            v-for="opt in basemapOptions"
            :key="opt.id"
            type="button"
            class="min-h-[34px] rounded-[8px] border px-2.5 text-left text-[12.5px] font-medium transition-colors"
            :class="
              basemap === opt.id
                ? 'border-[#0f172a] bg-[#0f172a] text-white'
                : 'border-[#e5e7eb] bg-white text-[#475569] hover:border-[#9ca3af] hover:text-[#0f172a]'
            "
            @click="emit('update:basemap', opt.id)"
          >
            {{ opt.label }}
          </button>
        </div>
      </div>

      <div class="space-y-2.5 border-t border-[#e2eaf4] pt-3.5">
        <p class="text-[12.5px] font-semibold text-[#475569]">{{ t.layer.thematic }}</p>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[13.5px] text-[#0f172a]">
          <span>{{ t.layer.zones }}</span>
          <input type="checkbox" class="h-4 w-4 accent-[#0f172a]" :checked="layers.zones" @change="toggleLayer('zones')" />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[13.5px] text-[#0f172a]">
          <span>{{ t.layer.skl }}</span>
          <input type="checkbox" class="h-4 w-4 accent-[#0f172a]" :checked="layers.skl" @change="toggleLayer('skl')" />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[13.5px] text-[#0f172a]">
          <span>{{ t.layer.planBasis }}</span>
          <input type="checkbox" class="h-4 w-4 accent-[#0f172a]" :checked="layers.planBasis" @change="toggleLayer('planBasis')" />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[13.5px] text-[#0f172a]">
          <span>{{ t.layer.hydro }}</span>
          <input type="checkbox" class="h-4 w-4 accent-[#0f172a]" :checked="layers.hydro" @change="toggleLayer('hydro')" />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[13.5px] text-[#0f172a]">
          <span>{{ t.layer.villages }}</span>
          <input type="checkbox" class="h-4 w-4 accent-[#0f172a]" :checked="layers.villages" @change="toggleLayer('villages')" />
        </label>
      </div>

      <div class="mt-4 border-t border-[#e2eaf4] pt-3.5">
        <div class="mb-2 flex items-center justify-between text-[12.5px] text-[#475569]">
          <span>{{ t.layer.opacity }}</span>
          <span class="font-mono-num font-semibold text-[#0f172a]">{{ Math.round(opacity * 100) }}%</span>
        </div>
        <input
          type="range"
          min="0.15"
          max="0.90"
          step="0.05"
          :value="opacity"
          @input="onOpacityInput"
          class="w-full accent-[#0f172a]"
        />
      </div>
    </div>

    <!-- Mobile native bottom sheet (never clipped by map frame or overlapping attribution/north arrow) -->
    <Teleport to="body">
      <div
        v-if="open"
        class="fixed inset-0 z-[1100] sm:hidden no-print"
        role="dialog"
        aria-modal="true"
        :aria-label="t.layer.button"
      >
        <div
          class="absolute inset-0 bg-[#0f172a]/35 backdrop-blur-[1px]"
          @click="open = false"
        />
        <div
          class="editorial-panel absolute inset-x-0 bottom-0 max-h-[82dvh] overflow-y-auto overscroll-contain rounded-t-[18px] bg-white px-5 pb-[calc(1.25rem+env(safe-area-inset-bottom,0px))] pt-2.5 shadow-[0_-10px_36px_rgba(15,23,42,0.16)]"
        >
          <div class="mx-auto mb-3 h-1 w-10 rounded-full bg-[#cbd5e1]" aria-hidden="true" />
          <div class="mb-4 flex items-center justify-between border-b border-[#e5e7eb] pb-3">
            <h2 class="text-[16px] font-semibold tracking-[-0.015em] text-[#0f172a]">
              {{ t.layer.button }}
            </h2>
            <button
              type="button"
              class="flex h-10 w-10 items-center justify-center rounded-[8px] text-[#475569] active:bg-[#f1f5f9]"
              :aria-label="isEn ? 'Close' : 'Tutup'"
              @click="open = false"
            >
              <svg class="h-4.5 w-4.5" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                <path d="M4 4l8 8M12 4l-8 8" stroke-linecap="round" />
              </svg>
            </button>
          </div>

          <div class="mb-5">
            <p class="mb-2.5 text-[12.5px] font-semibold text-[#64748b]">{{ t.layer.basemap }}</p>
            <div class="grid grid-cols-2 gap-2">
              <button
                v-for="opt in basemapOptions"
                :key="opt.id"
                type="button"
                class="min-h-[44px] rounded-[10px] border px-3 text-left text-[13.5px] font-medium transition-colors active:scale-[0.98]"
                :class="
                  basemap === opt.id
                    ? 'border-[#0f172a] bg-[#0f172a] text-white'
                    : 'border-[#e5e7eb] bg-white text-[#334155]'
                "
                @click="emit('update:basemap', opt.id)"
              >
                {{ opt.label }}
              </button>
            </div>
          </div>

          <div class="border-t border-[#e5e7eb] pt-4">
            <p class="mb-1.5 text-[12.5px] font-semibold text-[#64748b]">{{ t.layer.thematic }}</p>
            <div class="divide-y divide-[#f1f5f9]">
              <label class="flex min-h-[46px] cursor-pointer items-center justify-between gap-3 text-[14.5px] text-[#0f172a]">
                <span>{{ t.layer.zones }}</span>
                <input type="checkbox" class="h-5 w-5 accent-[#0f172a]" :checked="layers.zones" @change="toggleLayer('zones')" />
              </label>

              <label class="flex min-h-[46px] cursor-pointer items-center justify-between gap-3 text-[14.5px] text-[#0f172a]">
                <span>{{ t.layer.skl }}</span>
                <input type="checkbox" class="h-5 w-5 accent-[#0f172a]" :checked="layers.skl" @change="toggleLayer('skl')" />
              </label>

              <label class="flex min-h-[46px] cursor-pointer items-center justify-between gap-3 text-[14.5px] text-[#0f172a]">
                <span>{{ t.layer.planBasis }}</span>
                <input type="checkbox" class="h-5 w-5 accent-[#0f172a]" :checked="layers.planBasis" @change="toggleLayer('planBasis')" />
              </label>

              <label class="flex min-h-[46px] cursor-pointer items-center justify-between gap-3 text-[14.5px] text-[#0f172a]">
                <span>{{ t.layer.hydro }}</span>
                <input type="checkbox" class="h-5 w-5 accent-[#0f172a]" :checked="layers.hydro" @change="toggleLayer('hydro')" />
              </label>

              <label class="flex min-h-[46px] cursor-pointer items-center justify-between gap-3 text-[14.5px] text-[#0f172a]">
                <span>{{ t.layer.villages }}</span>
                <input type="checkbox" class="h-5 w-5 accent-[#0f172a]" :checked="layers.villages" @change="toggleLayer('villages')" />
              </label>
            </div>
          </div>

          <div class="mt-4 border-t border-[#e5e7eb] pt-4">
            <div class="mb-2.5 flex items-center justify-between text-[13px] text-[#64748b]">
              <span>{{ t.layer.opacity }}</span>
              <span class="font-mono-num font-semibold text-[#0f172a]">{{ Math.round(opacity * 100) }}%</span>
            </div>
            <input
              type="range"
              min="0.15"
              max="0.90"
              step="0.05"
              :value="opacity"
              @input="onOpacityInput"
              class="h-7 w-full accent-[#0f172a]"
            />
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

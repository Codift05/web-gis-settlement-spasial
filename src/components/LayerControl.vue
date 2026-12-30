<script setup lang="ts">
import { computed, ref } from 'vue';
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

const { t } = useI18n();
const open = ref(false);

const basemapOptions = computed<{ id: BasemapMode; label: string }[]>(() => [
  { id: 'positron', label: t.value.layer.positron },
  { id: 'topo', label: t.value.layer.topo },
  { id: 'satellite', label: t.value.layer.satellite },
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
  <div class="relative z-[500] no-print">
    <button
      type="button"
      class="btn-t btn-t--compact border border-[#e5e7eb] bg-white text-[#0f172a] shadow-[0_2px_8px_rgba(15,23,42,0.06)] hover:bg-[#f8fafc]"
      @click="open = !open"
      :aria-expanded="open"
    >
      <svg class="h-3.5 w-3.5 text-[#5c5c5c]" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
        <path d="M8 2L14 5.2L8 8.4L2 5.2L8 2Z" stroke-linejoin="round" />
        <path d="M2 8.2L8 11.4L14 8.2" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M2 11.2L8 14.4L14 11.2" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
      <span>{{ t.layer.button }}</span>
    </button>

    <div
      v-if="open"
      class="mt-2 w-72 rounded-[16px] bg-white/96 p-4 shadow-[0_8px_28px_rgba(15,23,42,0.1)] backdrop-blur-md"
    >
      <div class="mb-4">
        <p class="mb-2 text-[13px] font-medium text-[#5b6b82]">{{ t.layer.basemap }}</p>
        <div class="grid grid-cols-2 gap-1.5">
          <button
            v-for="opt in basemapOptions"
            :key="opt.id"
            type="button"
            class="min-h-[32px] rounded-[8px] border px-2.5 text-left text-[12.5px] font-medium transition-colors"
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
        <p class="text-[13px] font-medium text-[#5b6b82]">{{ t.layer.thematic }}</p>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[14px] text-[#111111]">
          <span>{{ t.layer.zones }}</span>
          <input
            type="checkbox"
            class="h-4 w-4 accent-[#1a4be0]"
            :checked="layers.zones"
            @change="toggleLayer('zones')"
          />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[14px] text-[#111111]">
          <span>{{ t.layer.skl }}</span>
          <input
            type="checkbox"
            class="h-4 w-4 accent-[#1a4be0]"
            :checked="layers.skl"
            @change="toggleLayer('skl')"
          />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[14px] text-[#111111]">
          <span>{{ t.layer.planBasis }}</span>
          <input
            type="checkbox"
            class="h-4 w-4 accent-[#1a4be0]"
            :checked="layers.planBasis"
            @change="toggleLayer('planBasis')"
          />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[14px] text-[#111111]">
          <span>{{ t.layer.hydro }}</span>
          <input
            type="checkbox"
            class="h-4 w-4 accent-[#1a4be0]"
            :checked="layers.hydro"
            @change="toggleLayer('hydro')"
          />
        </label>

        <label class="flex cursor-pointer items-center justify-between gap-3 text-[14px] text-[#111111]">
          <span>{{ t.layer.villages }}</span>
          <input
            type="checkbox"
            class="h-4 w-4 accent-[#1a4be0]"
            :checked="layers.villages"
            @change="toggleLayer('villages')"
          />
        </label>
      </div>

      <div class="mt-4 border-t border-[#e2eaf4] pt-3.5">
        <div class="mb-2 flex items-center justify-between text-[13px] text-[#5b6b82]">
          <span>{{ t.layer.opacity }}</span>
          <span class="font-mono-num font-medium text-[#0f172a]">{{ Math.round(opacity * 100) }}%</span>
        </div>
        <input
          type="range"
          min="0.15"
          max="0.90"
          step="0.05"
          :value="opacity"
          @input="onOpacityInput"
          class="w-full accent-[#3b5bdb]"
        />
      </div>
    </div>
  </div>
</template>

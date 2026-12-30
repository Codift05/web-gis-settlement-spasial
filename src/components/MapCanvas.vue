<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import L from 'leaflet';
import type {
  BasemapMode,
  LayerVisibility,
  VillageSummary,
  ZoneFeature,
  ZoneFeatureCollection,
} from '../types/spatial';
import LayerControl from './LayerControl.vue';
import { useI18n } from '../composables/useI18n';

const props = defineProps<{
  geojson: ZoneFeatureCollection | null;
  villageBoundaries: GeoJSON.FeatureCollection | null;
  osmRoads: GeoJSON.FeatureCollection | null;
  osmWaterways: GeoJSON.FeatureCollection | null;
  villages: VillageSummary[];
  layers: LayerVisibility;
  opacity: number;
  basemap: BasemapMode;
  selectedPoint: { lat: number; lon: number } | null;
  selectedZoneId: string | null;
}>();

const emit = defineEmits<{
  (e: 'map-click', lat: number, lon: number): void;
  (e: 'update:layers', val: LayerVisibility): void;
  (e: 'update:opacity', val: number): void;
  (e: 'update:basemap', val: BasemapMode): void;
}>();

const { locale, t, trTier, trSkl } = useI18n();
const containerEl = ref<HTMLDivElement | null>(null);
const cursorCoords = ref<{ lat: number; lon: number } | null>(null);

// Referensi garis pantai & Sungai Lolak (selaras dengan rust-spatial/src/lib.rs)
const COASTLINE_LATLNG: [number, number][] = [
  [0.858, 123.88],
  [0.868, 123.915],
  [0.872, 123.944],
  [0.878, 123.972],
  [0.892, 124.0],
  [0.898, 124.02],
  [0.896, 124.04],
  [0.89, 124.06],
  [0.884, 124.085],
  [0.876, 124.115],
];

const RIVER_LOLAK_LATLNG: [number, number][] = [
  [0.775, 124.042],
  [0.798, 124.032],
  [0.818, 124.02],
  [0.838, 124.012],
  [0.86, 124.005],
  [0.876, 124.004],
  [0.894, 124.008],
];

let map: L.Map | null = null;
let tileLayers: Partial<Record<BasemapMode, L.Layer>> = {};
let activeTileLayer: L.Layer | null = null;
let zoneLayer: L.GeoJSON | null = null;
let boundaryLayer: L.GeoJSON | null = null;
let hydroLayer: L.LayerGroup | null = null;
let labelLayer: L.LayerGroup | null = null;
let pinMarker: L.Marker | null = null;

function isDarkBasemap(): boolean {
  return props.basemap === 'dark' || props.basemap === 'satellite';
}

function colorForFeature(feat: ZoneFeature): { fill: string; stroke: string } {
  const p = feat.properties;
  const dark = isDarkBasemap();
  const subtleStroke = dark ? 'rgba(255,255,255,0.42)' : 'rgba(255,255,255,0.75)';

  if (props.layers.planBasis) {
    return p.basis_rencana.includes('RDTR')
      ? { fill: '#206389', stroke: subtleStroke }
      : { fill: '#888c8c', stroke: subtleStroke };
  }
  if (props.layers.skl) {
    if (p.kelas_skl === 'Tinggi') return { fill: '#23845e', stroke: subtleStroke };
    if (p.kelas_skl === 'Sedang') return { fill: '#d19a1b', stroke: subtleStroke };
    return { fill: '#c04a42', stroke: subtleStroke };
  }
  if (p.tingkat_kendali === 'Dapat Dilanjutkan') {
    return { fill: '#23845e', stroke: subtleStroke };
  }
  if (p.tingkat_kendali === 'Dibatasi') {
    return { fill: '#d19a1b', stroke: subtleStroke };
  }
  return { fill: '#c04a42', stroke: subtleStroke };
}

function styleForFeature(feat: ZoneFeature): L.PathOptions {
  const c = colorForFeature(feat);
  const selected = props.selectedZoneId !== null && feat.properties.id_zona === props.selectedZoneId;
  if (selected) {
    return {
      fillColor: c.fill,
      fillOpacity: Math.min(props.opacity + 0.24, 0.85),
      color: isDarkBasemap() ? '#ffffff' : '#1a4be0',
      weight: 2.4,
      opacity: 1,
    };
  }
  return {
    fillColor: c.fill,
    fillOpacity: props.opacity,
    color: c.fill,
    weight: 0.4,
    opacity: 0.35,
  };
}

function showAnyPolygonLayer(): boolean {
  return props.layers.zones || props.layers.planBasis || props.layers.skl;
}

function rebuildGeoJson() {
  if (!map || !props.geojson) return;
  if (zoneLayer) {
    zoneLayer.remove();
    zoneLayer = null;
  }
  if (!showAnyPolygonLayer()) return;

  zoneLayer = L.geoJSON(props.geojson as unknown as GeoJSON.GeoJsonObject, {
    style: (feature) => styleForFeature(feature as unknown as ZoneFeature),
    onEachFeature: (feature, layer) => {
      const f = feature as unknown as ZoneFeature;
      const p = f.properties;
      layer.bindTooltip(
        `<div style="font-size:12px;line-height:1.45"><strong>${t.value.map.villagePrefix} ${p.nama_desa}</strong><br/>${trTier(p.tingkat_kendali)} · SKL ${trSkl(p.kelas_skl)}<br/><span style="color:#5c5c5c">${p.basis_rencana}</span></div>`,
        { sticky: true, direction: 'top', opacity: 0.98 },
      );

      layer.on('mouseover', () => {
        const path = layer as L.Path;
        if (props.selectedZoneId !== p.id_zona) {
          path.setStyle({
            weight: 2,
            color: isDarkBasemap() ? '#ffffff' : '#111111',
            fillOpacity: Math.min(props.opacity + 0.18, 0.82),
          });
        }
        path.bringToFront();
      });

      layer.on('mouseout', () => {
        (layer as L.Path).setStyle(styleForFeature(f));
      });
    },
  }).addTo(map);
}

function rebuildBoundaries() {
  if (!map) return;
  if (boundaryLayer) {
    boundaryLayer.remove();
    boundaryLayer = null;
  }
  if (!props.villageBoundaries) return;

  boundaryLayer = L.geoJSON(props.villageBoundaries, {
    interactive: false,
    style: {
      fill: false,
      color: isDarkBasemap() ? 'rgba(255,255,255,0.62)' : 'rgba(17,17,17,0.42)',
      weight: 1.0,
      opacity: 0.9,
    },
  }).addTo(map);
}

function rebuildHydro() {
  if (!map) return;
  if (hydroLayer) {
    hydroLayer.remove();
    hydroLayer = null;
  }
  if (!props.layers.hydro) return;

  const group = L.layerGroup();
  const riverColor = isDarkBasemap() ? '#7dd3fc' : '#1d6fa5';
  const roadColor = isDarkBasemap() ? 'rgba(255,255,255,0.48)' : 'rgba(17,17,17,0.45)';

  if (props.osmRoads) {
    L.geoJSON(props.osmRoads, {
      interactive: false,
      style: { color: roadColor, weight: 1.3, opacity: 0.85 },
    }).addTo(group);
  }

  if (props.osmWaterways) {
    L.geoJSON(props.osmWaterways, {
      interactive: false,
      style: { color: riverColor, weight: 1.8, opacity: 0.9 },
    }).addTo(group);
  } else {
    L.polyline(RIVER_LOLAK_LATLNG, {
      color: riverColor,
      weight: 2.0,
      opacity: 0.9,
      interactive: false,
    }).addTo(group);
    L.polyline(COASTLINE_LATLNG, {
      color: riverColor,
      weight: 1.5,
      dashArray: '5, 5',
      opacity: 0.7,
      interactive: false,
    }).addTo(group);
  }

  group.addTo(map);
  hydroLayer = group;
}

function rebuildLabels() {
  if (!map) return;
  if (labelLayer) {
    labelLayer.remove();
    labelLayer = null;
  }
  if (!props.layers.villages || !props.villages.length) return;

  const dark = isDarkBasemap();
  const textColor = dark ? '#ffffff' : '#111111';
  const halo = dark ? '0 0 3px #111, 0 0 5px #111' : '0 0 3px #fff, 0 0 4px #fff';

  const group = L.layerGroup();
  for (const v of props.villages) {
    const icon = L.divIcon({
      className: 'village-label-icon',
      html: `<div style="white-space:nowrap;font-size:10px;font-weight:500;color:${textColor};text-shadow:${halo};transform:translate(-50%,-50%);pointer-events:none;opacity:0.9;">${v.nama_desa}</div>`,
      iconSize: [0, 0],
    });
    L.marker([v.centroid[0], v.centroid[1]], { icon, interactive: false }).addTo(group);
  }
  group.addTo(map);
  labelLayer = group;
}

function syncBasemap() {
  if (!map) return;
  const target = tileLayers[props.basemap];
  if (!target) return;
  if (activeTileLayer && activeTileLayer !== target) {
    map.removeLayer(activeTileLayer);
  }
  if (!map.hasLayer(target)) {
    target.addTo(map);
  }
  activeTileLayer = target;
}

function syncPin() {
  if (!map) return;
  if (!props.selectedPoint) {
    if (pinMarker) {
      pinMarker.remove();
      pinMarker = null;
    }
    return;
  }
  const latLng: L.LatLngExpression = [props.selectedPoint.lat, props.selectedPoint.lon];
  if (!pinMarker) {
    const icon = L.divIcon({
      className: '',
      html: '<div class="lolak-pin"></div>',
      iconSize: [24, 24],
      iconAnchor: [12, 12],
    });
    pinMarker = L.marker(latLng, { icon, zIndexOffset: 1000 }).addTo(map);
  } else {
    pinMarker.setLatLng(latLng);
  }
}

function fitToVillage(village: VillageSummary) {
  if (!map) return;
  const [minLon, minLat, maxLon, maxLat] = village.bbox;
  map.fitBounds(
    [
      [minLat, minLon],
      [maxLat, maxLon],
    ],
    { padding: [48, 48], maxZoom: 14 },
  );
}

function fitOverview() {
  if (!map || !zoneLayer) return;
  map.fitBounds(zoneLayer.getBounds(), { padding: [20, 20] });
}

function invalidate() {
  map?.invalidateSize();
}

defineExpose({ fitToVillage, fitOverview, invalidate });

onMounted(() => {
  if (!containerEl.value) return;

  map = L.map(containerEl.value, {
    center: [0.822, 124.002],
    zoom: 11,
    zoomSnap: 0.25,
    zoomControl: true,
    preferCanvas: true,
  });
  map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');

  tileLayers = {
    positron: L.layerGroup([
      L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
        {
          maxZoom: 16,
          attribution: 'Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ',
        },
      ),
      L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}',
        {
          maxZoom: 16,
          opacity: 0.9,
        },
      ),
    ]),
    topo: L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}',
      {
        maxZoom: 18,
        attribution: 'Tiles &copy; Esri',
      },
    ),
    satellite: L.layerGroup([
      L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        {
          maxZoom: 18,
          attribution: 'Tiles &copy; Esri &mdash; Maxar, Earthstar Geographics',
        },
      ),
      L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',
        {
          maxZoom: 18,
          opacity: 0.85,
        },
      ),
    ]),
    dark: L.layerGroup([
      L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}',
        {
          maxZoom: 16,
          attribution: 'Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ',
        },
      ),
      L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}',
        {
          maxZoom: 16,
          opacity: 0.9,
        },
      ),
    ]),
    osm: L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap contributors',
    }),
  };

  syncBasemap();
  L.control.scale({ imperial: false, metric: true, position: 'bottomleft' }).addTo(map);

  rebuildGeoJson();
  rebuildBoundaries();
  rebuildHydro();
  rebuildLabels();
  syncPin();

  if (boundaryLayer) {
    map.fitBounds(boundaryLayer.getBounds(), { padding: [20, 20] });
  } else if (zoneLayer) {
    map.fitBounds(zoneLayer.getBounds(), { padding: [20, 20] });
  }

  map.on('click', (e: L.LeafletMouseEvent) => {
    emit('map-click', e.latlng.lat, e.latlng.lng);
  });

  map.on('mousemove', (e: L.LeafletMouseEvent) => {
    cursorCoords.value = { lat: e.latlng.lat, lon: e.latlng.lng };
  });

  map.on('mouseout', () => {
    cursorCoords.value = null;
  });
});

onBeforeUnmount(() => {
  map?.remove();
  map = null;
});

watch(() => props.geojson, rebuildGeoJson);
watch(
  () => [props.layers.zones, props.layers.planBasis, props.layers.skl, props.opacity, locale.value, props.selectedZoneId, props.basemap],
  rebuildGeoJson,
);
watch(() => [props.villageBoundaries, props.basemap], rebuildBoundaries);
watch(() => [props.layers.hydro, props.osmRoads, props.osmWaterways, props.basemap], rebuildHydro);
watch(() => [props.layers.villages, props.villages, props.basemap], rebuildLabels);
watch(() => props.basemap, syncBasemap);
watch(() => props.selectedPoint, syncPin, { deep: true });
</script>

<template>
  <div class="relative h-full w-full overflow-hidden bg-[#f4f4f4]">
    <div ref="containerEl" class="h-full w-full" :aria-label="t.map.ariaLabel" />

    <!-- Top-right controls (stay fixed in corner even when desktop layer popover opens) -->
    <div class="absolute right-2.5 top-2.5 z-[500] flex flex-col items-end gap-2 sm:right-3 sm:top-3">
      <LayerControl
        :layers="layers"
        :opacity="opacity"
        :basemap="basemap"
        @update:layers="emit('update:layers', $event)"
        @update:opacity="emit('update:opacity', $event)"
        @update:basemap="emit('update:basemap', $event)"
      />
      <button
        type="button"
        class="btn-t btn-t--compact whitespace-nowrap border border-[#e5e7eb] bg-white text-[#0f172a] shadow-[0_2px_8px_rgba(15,23,42,0.06)] hover:bg-[#f8fafc] no-print"
        @click="fitOverview"
      >
        {{ t.map.zoomFull }}
      </button>
    </div>

    <!-- North arrow (below zoom buttons on mobile to guarantee zero overlap with LayerControl) -->
    <div
      class="pointer-events-none absolute left-2.5 top-[102px] z-[400] flex h-11 w-10 flex-col items-center justify-center rounded-[10px] border border-[#e5e7eb] bg-white/96 shadow-[0_2px_8px_rgba(15,23,42,0.06)] sm:left-[60px] sm:top-3 sm:w-9 sm:rounded-[8px] no-print"
      :aria-label="t.map.northAria"
    >
      <span class="font-mono-num text-[10px] font-semibold leading-none text-[#0f172a]">{{ t.map.northLabel }}</span>
      <svg class="mt-0.5 h-5 w-4" viewBox="0 0 16 20" aria-hidden="true">
        <polygon points="8,1 13,18 8,14" fill="#0f172a" />
        <polygon points="8,1 3,18 8,14" fill="#cbd5e1" />
      </svg>
    </div>

    <!-- Quick 1-click basemap switcher (crisp 8px segmented bar, clean gap above coordinates) -->
    <div
      class="absolute bottom-[50px] left-2.5 z-[400] hidden items-center gap-0.5 rounded-[8px] border border-[#e5e7eb] bg-white/96 p-0.5 shadow-[0_2px_10px_rgba(15,23,42,0.07)] backdrop-blur-sm sm:flex no-print"
      role="group"
      :aria-label="t.layer.basemap"
    >
      <button
        v-for="mode in (['satellite', 'topo', 'positron', 'dark'] as BasemapMode[])"
        :key="mode"
        type="button"
        class="rounded-[6px] px-2.5 py-1 text-[12px] font-medium transition-[background-color,color] duration-150"
        :class="basemap === mode ? 'bg-[#0f172a] text-white' : 'text-[#475569] hover:bg-[#f1f5f9] hover:text-[#0f172a]'"
        @click="emit('update:basemap', mode)"
      >
        {{ t.layer[mode] }}
      </button>
    </div>

    <!-- Live cursor coordinate readout (clear horizontal offset past scale bar & vertical gap below switcher) -->
    <div
      v-if="cursorCoords"
      class="pointer-events-none absolute bottom-2.5 left-[128px] z-[400] hidden rounded-[6px] border border-[#e5e7eb] bg-white/95 px-2.5 py-1 font-mono-num text-[11px] leading-none text-[#334155] shadow-[0_2px_8px_rgba(15,23,42,0.06)] md:block no-print"
    >
      {{ cursorCoords.lat.toFixed(5) }}° N, {{ cursorCoords.lon.toFixed(5) }}° E · EPSG:4326
    </div>

    <!-- Dynamic floating cartographic legend (compact on mobile, clear of attribution & scale) -->
    <div
      class="absolute bottom-6 right-2.5 z-[400] max-w-[168px] rounded-[9px] border border-[#e5e7eb] bg-white/96 px-2.5 py-1.5 text-[10.5px] leading-tight shadow-[0_2px_10px_rgba(15,23,42,0.07)] backdrop-blur-sm sm:bottom-7 sm:right-3 sm:max-w-none sm:rounded-[10px] sm:px-3.5 sm:py-2.5 sm:text-[12.5px] sm:leading-normal no-print"
    >
      <template v-if="layers.planBasis">
        <p class="mb-1 font-medium text-[#111111] sm:mb-2">{{ t.map.legendPlanTitle }}</p>
        <div class="space-y-1 text-[#333333] sm:space-y-1.5">
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#206389] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendRdtr }}</span>
          </div>
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#888c8c] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendRtrw }}</span>
          </div>
        </div>
      </template>

      <template v-else-if="layers.skl">
        <p class="mb-1 font-medium text-[#111111] sm:mb-2">{{ t.map.legendSklTitle }}</p>
        <div class="space-y-1 text-[#333333] sm:space-y-1.5">
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#23845e] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendSklHigh }}</span>
          </div>
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#d19a1b] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendSklMed }}</span>
          </div>
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#c04a42] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendSklLow }}</span>
          </div>
        </div>
      </template>

      <template v-else>
        <p class="mb-1 font-medium text-[#111111] sm:mb-2">{{ t.map.legendZoneTitle }}</p>
        <div class="space-y-1 text-[#333333] sm:space-y-1.5">
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#23845e] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendZ1 }}</span>
          </div>
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#d19a1b] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendZ2 }}</span>
          </div>
          <div class="flex items-center gap-2 sm:gap-2.5">
            <span class="inline-block h-2.5 w-3 shrink-0 rounded-[2px] bg-[#c04a42] sm:h-3 sm:w-4" />
            <span>{{ t.map.legendZ3 }}</span>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

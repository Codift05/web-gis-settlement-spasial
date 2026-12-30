<script setup lang="ts">
import { computed } from 'vue';
import type { ZoneFeatureCollection } from '../types/spatial';
import { useI18n } from '../composables/useI18n';

const props = defineProps<{
  geojson: ZoneFeatureCollection | null;
  lat: number;
  lon: number;
  selectedZoneId: string | null;
}>();

const { isEn, t } = useI18n();

const W = 560;
const H = 250;
const PAD = 16;

// Fixed geographic extent of Lolak District (computed from Kemendagri 71.01.12)
const bounds = { minLon: 123.852, maxLon: 124.122, minLat: 0.646, maxLat: 0.935 };
const lonSpan = bounds.maxLon - bounds.minLon;
const latSpan = bounds.maxLat - bounds.minLat;

// Preserve aspect ratio cleanly centered inside the SVG frame
const proj = computed(() => {
  const innerW = W - PAD * 2 - 140; // reserve right side for crisp legend
  const innerH = H - PAD * 2;
  const scale = Math.min(innerW / lonSpan, innerH / latSpan);
  const drawW = lonSpan * scale;
  const drawH = latSpan * scale;
  const ox = PAD + (innerW - drawW) / 2;
  const oy = PAD + (innerH - drawH) / 2;
  return {
    toX: (x: number) => ox + (x - bounds.minLon) * scale,
    toY: (y: number) => oy + (bounds.maxLat - y) * scale,
    ox,
    oy,
    drawW,
    drawH,
  };
});

function ringsToPath(rings: number[][][]): string {
  const { toX, toY } = proj.value;
  return rings
    .map((ring) => {
      if (!ring.length) return '';
      return ring
        .map(([x, y], i) => `${i === 0 ? 'M' : 'L'}${toX(x).toFixed(1)},${toY(y).toFixed(1)}`)
        .join('') + 'Z';
    })
    .join(' ');
}

function tierColor(tier: string): string {
  if (tier === 'Dapat Dilanjutkan') return '#23845e';
  if (tier === 'Dibatasi') return '#d19a1b';
  return '#c04a42';
}

const paths = computed(() => {
  const features = props.geojson?.features ?? [];
  return features.map((f) => {
    const d =
      f.geometry.type === 'Polygon'
        ? ringsToPath(f.geometry.coordinates)
        : f.geometry.coordinates.map((poly) => ringsToPath(poly)).join(' ');
    return {
      id: f.properties.id_zona,
      d,
      fill: tierColor(f.properties.tingkat_kendali),
      selected: f.properties.id_zona === props.selectedZoneId,
    };
  });
});

const pinXY = computed(() => {
  const { toX, toY } = proj.value;
  return {
    x: toX(props.lon),
    y: toY(props.lat),
  };
});

const pinInFrame = computed(
  () =>
    props.lon >= bounds.minLon &&
    props.lon <= bounds.maxLon &&
    props.lat >= bounds.minLat &&
    props.lat <= bounds.maxLat,
);
</script>

<template>
  <figure class="print-map-frame">
    <svg
      :viewBox="`0 0 ${W} ${H}`"
      class="block h-auto w-full border border-[#cbd5e1] bg-[#f8fafc]"
      role="img"
      :aria-label="t.map.ariaLabel"
    >
      <!-- Subtle graticule border around map area -->
      <rect
        :x="proj.ox"
        :y="proj.oy"
        :width="proj.drawW"
        :height="proj.drawH"
        fill="#f1f5f9"
        stroke="#cbd5e1"
        stroke-width="0.6"
      />

      <!-- Real vector polygons from zona_pengendalian_lolak.geojson -->
      <path
        v-for="p in paths"
        :key="p.id"
        :d="p.d"
        :fill="p.fill"
        fill-opacity="0.82"
        :stroke="p.selected ? '#0f172a' : '#ffffff'"
        :stroke-width="p.selected ? 1.4 : 0.2"
        fill-rule="evenodd"
      />

      <!-- Exact clicked coordinate crosshair pin -->
      <g v-if="pinInFrame">
        <circle :cx="pinXY.x" :cy="pinXY.y" r="8" fill="#ffffff" fill-opacity="0.85" stroke="#0f172a" stroke-width="1.2" />
        <line :x1="pinXY.x - 11" :y1="pinXY.y" :x2="pinXY.x + 11" :y2="pinXY.y" stroke="#0f172a" stroke-width="0.8" />
        <line :x1="pinXY.x" :y1="pinXY.y - 11" :x2="pinXY.x" :y2="pinXY.y + 11" stroke="#0f172a" stroke-width="0.8" />
        <circle :cx="pinXY.x" :cy="pinXY.y" r="3.4" fill="#2f55d4" stroke="#ffffff" stroke-width="1" />
      </g>

      <!-- North arrow -->
      <g :transform="`translate(${proj.ox + 16}, ${proj.oy + 22})`">
        <text x="0" y="-10" text-anchor="middle" font-size="8.5" font-weight="700" fill="#0f172a">{{ t.map.northLabel }}</text>
        <polygon points="0,-7 4,6 0,3" fill="#0f172a" />
        <polygon points="0,-7 -4,6 0,3" fill="#cbd5e1" />
      </g>

      <!-- Right-side clean cartographic legend -->
      <g transform="translate(422, 34)">
        <text x="0" y="0" font-size="9.5" font-weight="700" fill="#0f172a">{{ t.map.legendZoneTitle }}</text>

        <rect x="0" y="14" width="11" height="8" fill="#23845e" />
        <text x="16" y="21.5" font-size="8.5" fill="#334155">{{ t.map.legendZ1 }}</text>

        <rect x="0" y="30" width="11" height="8" fill="#d19a1b" />
        <text x="16" y="37.5" font-size="8.5" fill="#334155">{{ t.map.legendZ2 }}</text>

        <rect x="0" y="46" width="11" height="8" fill="#c04a42" />
        <text x="16" y="53.5" font-size="8.5" fill="#334155">{{ t.map.legendZ3 }}</text>

        <circle cx="5.5" cy="70" r="3.5" fill="#2f55d4" stroke="#0f172a" stroke-width="0.9" />
        <text x="16" y="73" font-size="8.5" fill="#0f172a" font-weight="600">
          {{ lat.toFixed(5) }}° N
        </text>
        <text x="16" y="84" font-size="8.5" fill="#0f172a" font-weight="600">
          {{ lon.toFixed(5) }}° E
        </text>

        <line x1="0" y1="100" x2="118" y2="100" stroke="#e2e8f0" stroke-width="0.8" />
        <text x="0" y="115" font-size="7.8" fill="#64748b">CRS: EPSG:4326</text>
        <text x="0" y="127" font-size="7.8" fill="#64748b">
          {{ isEn ? '26 villages · 372 polygons' : '26 desa · 372 poligon' }}
        </text>
        <text x="0" y="139" font-size="7.8" fill="#64748b">Kemendagri 71.01.12</text>
        <text x="0" y="151" font-size="7.8" fill="#64748b">Terrarium DEM · OSM · ERA5</text>

        <text v-if="!pinInFrame" x="0" y="176" font-size="7.8" fill="#84231d" font-weight="600">
          {{ isEn ? 'Point is outside map extent' : 'Titik berada di luar batas peta' }}
        </text>
      </g>
    </svg>
  </figure>
</template>

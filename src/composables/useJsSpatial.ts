import type {
  BatchBenchmarkSummary,
  CheckLocationResult,
  ZoneFeatureCollection,
  ZoneProperties,
} from '../types/spatial';

interface IndexedPoly {
  bbox: [number, number, number, number];
  exterior: number[][];
  interiors: number[][][];
  props: ZoneProperties;
}

const COASTLINE: [number, number][] = [
  [123.88, 0.858],
  [123.915, 0.868],
  [123.944, 0.872],
  [123.972, 0.878],
  [124.0, 0.892],
  [124.02, 0.898],
  [124.04, 0.896],
  [124.06, 0.89],
  [124.085, 0.884],
  [124.115, 0.876],
];

const RIVER_LOLAK: [number, number][] = [
  [124.042, 0.775],
  [124.032, 0.798],
  [124.02, 0.818],
  [124.012, 0.838],
  [124.005, 0.86],
  [124.004, 0.876],
  [124.008, 0.894],
];

function haversineMeters(lon1: number, lat1: number, lon2: number, lat2: number): number {
  const R = 6371000;
  const toRad = Math.PI / 180;
  const dLat = (lat2 - lat1) * toRad;
  const dLon = (lon2 - lon1) * toRad;
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(lat1 * toRad) * Math.cos(lat2 * toRad) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

function pointToSegmentMeters(
  lon: number,
  lat: number,
  ax: number,
  ay: number,
  bx: number,
  by: number,
): number {
  const dx = bx - ax;
  const dy = by - ay;
  const lenSq = dx * dx + dy * dy;
  const t = lenSq <= 1e-18 ? 0 : Math.max(0, Math.min(1, ((lon - ax) * dx + (lat - ay) * dy) / lenSq));
  return haversineMeters(lon, lat, ax + t * dx, ay + t * dy);
}

function distanceToPolylineMeters(lon: number, lat: number, coords: number[][]): number {
  let best = Number.POSITIVE_INFINITY;
  for (let i = 0; i < coords.length - 1; i++) {
    const a = coords[i];
    const b = coords[i + 1];
    const d = pointToSegmentMeters(lon, lat, a[0], a[1], b[0], b[1]);
    if (d < best) best = d;
  }
  return Number.isFinite(best) ? best : 0;
}

function pointInRing(lon: number, lat: number, ring: number[][]): boolean {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const xi = ring[i][0];
    const yi = ring[i][1];
    const xj = ring[j][0];
    const yj = ring[j][1];
    const intersects = yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi + 1e-18) + xi;
    if (intersects) inside = !inside;
  }
  return inside;
}

function indexRing(rings: number[][][], props: ZoneProperties): IndexedPoly | null {
  if (!rings.length || rings[0].length < 4) return null;
  let minX = Number.POSITIVE_INFINITY;
  let minY = Number.POSITIVE_INFINITY;
  let maxX = Number.NEGATIVE_INFINITY;
  let maxY = Number.NEGATIVE_INFINITY;
  for (const [x, y] of rings[0]) {
    if (x < minX) minX = x;
    if (x > maxX) maxX = x;
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
  }
  return {
    bbox: [minX, minY, maxX, maxY],
    exterior: rings[0],
    interiors: rings.slice(1),
    props,
  };
}

export class JsSpatialEngine {
  private zones: IndexedPoly[] = [];

  loadGeoJson(collection: ZoneFeatureCollection): number {
    const indexed: IndexedPoly[] = [];
    for (const feat of collection.features) {
      if (feat.geometry.type === 'Polygon') {
        const p = indexRing(feat.geometry.coordinates, feat.properties);
        if (p) indexed.push(p);
      } else if (feat.geometry.type === 'MultiPolygon') {
        for (const poly of feat.geometry.coordinates) {
          const p = indexRing(poly, feat.properties);
          if (p) indexed.push(p);
        }
      }
    }
    this.zones = indexed;
    return indexed.length;
  }

  private findZoneIdx(lon: number, lat: number): number {
    for (let i = 0; i < this.zones.length; i++) {
      const z = this.zones[i];
      if (lon < z.bbox[0] || lon > z.bbox[2] || lat < z.bbox[1] || lat > z.bbox[3]) continue;
      if (!pointInRing(lon, lat, z.exterior)) continue;
      let inHole = false;
      for (const hole of z.interiors) {
        if (pointInRing(lon, lat, hole)) {
          inHole = true;
          break;
        }
      }
      if (!inHole) return i;
    }
    return -1;
  }

  checkLocation(lat: number, lon: number): CheckLocationResult {
    const t0 = performance.now();
    const idx = this.findZoneIdx(lon, lat);
    const coastal = distanceToPolylineMeters(lon, lat, COASTLINE);
    const river = distanceToPolylineMeters(lon, lat, RIVER_LOLAK);

    if (idx >= 0) {
      const z = this.zones[idx];
      const border = distanceToPolylineMeters(lon, lat, z.exterior);
      return {
        found: true,
        lat,
        lon,
        zone: z.props,
        nearest_border_distance_m: Math.round(border * 10) / 10,
        nearest_coastal_distance_m: Math.round(coastal * 10) / 10,
        nearest_river_distance_m: Math.round(river * 10) / 10,
        engine: 'JavaScript murni (Ray-Casting)',
        elapsed_ms: performance.now() - t0,
      };
    }

    let minBorder = Number.POSITIVE_INFINITY;
    for (const z of this.zones) {
      const d = distanceToPolylineMeters(lon, lat, z.exterior);
      if (d < minBorder) minBorder = d;
    }

    return {
      found: false,
      lat,
      lon,
      zone: null,
      nearest_border_distance_m: Number.isFinite(minBorder) ? Math.round(minBorder * 10) / 10 : 0,
      nearest_coastal_distance_m: Math.round(coastal * 10) / 10,
      nearest_river_distance_m: Math.round(river * 10) / 10,
      engine: 'JavaScript murni (Ray-Casting)',
      elapsed_ms: performance.now() - t0,
    };
  }

  batchCheckLocations(coords: Float64Array): BatchBenchmarkSummary {
    const pairs = Math.floor(coords.length / 2);
    let hits = 0;
    let misses = 0;
    for (let i = 0; i < pairs; i++) {
      const lat = coords[i * 2];
      const lon = coords[i * 2 + 1];
      if (this.findZoneIdx(lon, lat) >= 0) {
        hits++;
      } else {
        misses++;
      }
    }
    return {
      query_count: pairs,
      hit_count: hits,
      miss_count: misses,
      engine: 'JavaScript murni (Ray-Casting)',
    };
  }
}

/* tslint:disable */
/* eslint-disable */

/**
 * Menjalankan benchmark massal `point-in-polygon` untuk perbandingan Rust WASM vs JavaScript murni.
 * Input `coords` berupa array rata `[lat0, lon0, lat1, lon1, ...]`.
 */
export function batch_check_locations(coords: Float64Array | number[]): any;

/**
 * Menghitung jarak terdekat (meter) dari titik ke garis sempadan pantai / sungai / batas zona.
 */
export function calc_nearest_distance(lat: number, lon: number, kind: string): number;

/**
 * Mengecek kelayakan satu titik koordinat (lat, lon) terhadap seluruh poligon zona pengendalian.
 */
export function check_location(lat: number, lon: number): any;

/**
 * Memuat data GeoJSON (`zona_pengendalian_lolak.geojson`) ke indeks spasial memori WASM.
 */
export function load_geojson(geojson_str: string): number;

export function loaded_zone_count(): number;

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
    readonly memory: WebAssembly.Memory;
    readonly batch_check_locations: (a: number, b: number) => [number, number, number];
    readonly calc_nearest_distance: (a: number, b: number, c: number, d: number) => number;
    readonly check_location: (a: number, b: number) => [number, number, number];
    readonly load_geojson: (a: number, b: number) => [number, number, number];
    readonly loaded_zone_count: () => number;
    readonly __wbindgen_malloc: (a: number, b: number) => number;
    readonly __wbindgen_realloc: (a: number, b: number, c: number, d: number) => number;
    readonly __wbindgen_free: (a: number, b: number, c: number) => void;
    readonly __wbindgen_externrefs: WebAssembly.Table;
    readonly __externref_table_dealloc: (a: number) => void;
    readonly __wbindgen_start: () => void;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;

/**
 * Instantiates the given `module`, which can either be bytes or
 * a precompiled `WebAssembly.Module`.
 *
 * @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
 *
 * @returns {InitOutput}
 */
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
 * If `module_or_path` is {RequestInfo} or {URL}, makes a request and
 * for everything else, calls `WebAssembly.instantiate` directly.
 *
 * @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
 *
 * @returns {Promise<InitOutput>}
 */
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;

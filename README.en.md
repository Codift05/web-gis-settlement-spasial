# Spatial Control WebGIS

**Web-Based Settlement Suitability & Spatial Control System for Lolak District, Bolaang Mongondow Regency, North Sulawesi, Indonesia**  
Architecture: Cloud-GIS (Google Earth Engine + Google Colab) → **Vite + Vue 3 + Tailwind CSS + Leaflet + Rust WebAssembly (WASM)** → Vercel.

> Bahasa Indonesia: lihat [README.md](README.md).  
> Research Title: *"Analysis of Settlement Distribution Characteristics and WebGIS-Based Spatial Control in Lolak District, Bolaang Mongondow Regency"*  
> Authors: Miftahuddin S. Arsyad (Researcher & Software Engineer) & Siti Rahma Daeng Palalo (Urban & Regional Planning Researcher) — Sam Ratulangi University, 2026.

---

## Current Data Status (Scientific Transparency)

The files in `public/data/zona_pengendalian_lolak.geojson` and `public/data/ringkasan_26_desa.json` are currently **pre-GEE prototype data (`PROTOTIPE_INDIKATIF_PRA_GEE`)** generated from:
- Official **26 villages of Lolak District** and statutory coverage split between **RDTR (Regent Reg. No. 26/2021, 12 villages)** and **RTRW (Regional Reg. No. 2/2014, 14 villages)**.
- Real village center coordinates partitioned via gap-free Voronoi tessellation.
- Simulated SKL classes, NNA (`T`, `Z`), KLT, KB, and zonal areas strictly for UI verification, Rust WASM testing, and benchmarking.

**Replacing with final research outputs:** run `ggee-colab/01_gee_extract_lolak.js` in Google Earth Engine, process the outputs in `ggee-colab/02_colab_nna_skl_overlay.ipynb`, and overwrite the two files inside `public/data/`. No frontend code changes are required.

---

## Key Features & Bilingual UI

- **Instant ID / EN switcher** in the header (`localStorage`-persisted) translating navigation, map legends, tooltips, spatial control results, PP No. 21/2021 policy guidance, 26-village dashboard, methodology tables, and Markdown benchmark exports.
- **Client-side Rust WebAssembly engine** (`geo 0.28`, `wasm-bindgen 0.2.131`) performing point-in-polygon queries and coastal/river/boundary distance estimation directly in the browser with a pre-compiled `src/wasm/` bundle for zero-Rust Vercel builds.
- **Empirical benchmark suite** comparing Rust WASM vs. pure JavaScript (ray-casting) across 100, 1,000, and 5,000 deterministic query points with hit-count parity checks and one-click Markdown export.

---

## Geodetic Note

Lolak District lies north of the equator (**±0.72°–0.90° N**). All metric computations (hectares, 500 m edge-effect buffer for NNA, KLT/KB, and polygon overlay) in the GEE and Colab scripts use **`EPSG:32651` (WGS 84 / UTM Zone 51N)** before reprojection to **`EPSG:4326`** for WebGIS display.

---

## Local Development

```bash
# 1. Install frontend dependencies
npm install

# 2. (Optional) Rebuild Rust WASM bindings
#    Requires: rustup target add wasm32-unknown-unknown & wasm-pack
npm run wasm:build

# 3. Start dev server
npm run dev

# 4. Production build (used by Vercel)
npm run build
```

---

*Disclaimer: Outputs are indicative at the district/village scale and do not replace official spatial utilization approval (KKPR) from the Bolaang Mongondow Regency Government.*

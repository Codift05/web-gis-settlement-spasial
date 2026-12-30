# Spatial Control WebGIS

**Web-Based Settlement Suitability & Spatial Control System for Lolak District, Bolaang Mongondow Regency, North Sulawesi, Indonesia**  
Architecture: Open Geospatial Pipeline (Python / GEE / Colab) → **Vite + Vue 3 + Tailwind CSS + Leaflet + Rust WebAssembly (WASM)** → Vercel.

> Bahasa Indonesia: lihat [README.md](README.md).

---

## Preprint Publication & DOI

The research manuscript accompanying this system is published as a **Preprint** under **CC BY 4.0** (December 2026):

- **Title:** *WebGIS-Based Settlement Spatial Analysis and Control in Lolak District Using Open Geospatial Data and Rust WebAssembly*
- **Authors:**
  - **Miftahuddin S. Arsyad** — Informatics Engineering, Dept. of Electrical Engineering, Sam Ratulangi University ([ORCID](https://orcid.org/0009-0004-9767-3005))
  - **Siti Rahma Daeng Palalo** — Urban & Regional Planning, Dept. of Architecture, Sam Ratulangi University
- **DOI:** [`10.13140/RG.2.2.30684.01923`](https://doi.org/10.13140/RG.2.2.30684.01923)
- **ResearchGate:** [Preprint Publication Page](https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly)
- **PDF Manuscript:** [`paper_ieee_webgis_lolak.pdf`](paper_ieee_webgis_lolak.pdf) (IEEE Conference format, 6 pages)

### Citation

```text
Arsyad, M. S., & Daeng Palalo, S. R. (2026). WebGIS-Based Settlement Spatial
Analysis and Control in Lolak District Using Open Geospatial Data and Rust
WebAssembly. Preprint, ResearchGate. https://doi.org/10.13140/RG.2.2.30684.01923
```

---

## Spatial Data Status (`ANALISIS_RIIL_DEM_OSM_ERA5`)

The active datasets in `public/data/` are produced locally and reproducibly by `scripts/run_spatial_analysis_local.py` from real open-source inputs:
- **Official Kemendagri boundaries (`71.01.12`)** covering **26 villages / 47,013.8 ha** (`12` RDTR villages under Perbup No. 26/2021 = `7,322.6 ha`; `14` RTRW villages under Perda No. 2/2014 = `39,691.2 ha`).
- **AWS Open Data Terrarium DEM** (zoom 12, `~38.2 m/px`, 16 tiles) for elevation, slope (`%`), `>40%` hard limit, and TPI drainage proxy.
- **OpenStreetMap Overpass API (ODbL):** `7,506` buildings inside district boundaries, `822` raw road segments (`76` major roads displayed), and `43` waterways.
- **Open-Meteo ERA5 Historical Archive (2015–2024):** 5 sample stations (`2,718.0–3,429.9 mm/yr`).

**Key output:** `10,380.2 ha` (**22.1%**) Encouraged (`Z1`), `5,710.5 ha` (**12.1%**) Restricted (`Z2`), and `30,922.9 ha` (**65.8%**) Strictly Controlled (`Z3`) across `372` simplified polygons (`374.3 KB` raw / `37.9 KB` gzip).

*Limitations & future work:* hazard (`BPBD/InaRISK`), geology (`ESDM`), and soil (`BBSDLP`) layers currently use physical DEM/hydrology proxies; 5 upland/rural villages have zero mapped OSM buildings; field ground checks (OA ≥ 85%, Kappa ≥ 0.80) and SUS usability surveys (≥ 68) are outlined in the **Future Work** tab.

---

## Key Features

- **7-tab editorial bilingual UI (ID / EN):** interactive map & site-suitability check, 26-village dashboard with interactive slope-vs-Z3 scatter exploration, live data integrity audit, plain-language methodology, browser-based Rust WASM vs. JavaScript benchmark, future research roadmap, and testing overview.
- **Client-side Rust WebAssembly engine** (`geo 0.28`, `wasm-bindgen 0.2`) with pure JavaScript ray-casting fallback, 100% hit parity, and `0.0138 ms` mean single-query lookup across 372 polygons (Node.js v22.22.2).
- **Vector SVG print/PDF report (`FR-08`):** generates a clean single-page A4 site suitability summary embedding a full-district vector locator map with exact crosshair pin.

---

## Geodetic Note

Lolak District lies north of the equator (**±0.65°–0.92° N**, **123.86°–124.11° E**). Companion GEE/Colab scripts use **`EPSG:32651` (WGS 84 / UTM Zone 51N)**, the local Python pipeline uses a local equirectangular metric projection centered at `0.80° N` (error `<0.1%` across ~30 km), and web GeoJSON outputs are delivered in **`EPSG:4326`**.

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

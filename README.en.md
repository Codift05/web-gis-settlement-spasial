<div align="center">

<h1>WebGIS-Based Settlement Spatial Analysis and Control in Lolak District Using Open Geospatial Data and Rust WebAssembly</h1>

<p>
  <strong>An End-to-End, Zero-Backend Spatial Control WebGIS Companion Repository</strong><br />
  Lolak District, Bolaang Mongondow Regency, North Sulawesi, Indonesia (26 Villages, 47,013.8 ha)
</p>

<p>
  <a href="https://web-gis-settlement-spasial.vercel.app">
    <img src="https://img.shields.io/badge/Live_WebGIS-web--gis--settlement--spasial.vercel.app-0f172a?style=flat-square&logo=vercel&logoColor=white" alt="Live WebGIS" />
  </a>
  <a href="https://doi.org/10.13140/RG.2.2.30684.01923">
    <img src="https://img.shields.io/badge/DOI-10.13140%2FRG.2.2.30684.01923-1d4ed8?style=flat-square" alt="DOI" />
  </a>
  <a href="https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly">
    <img src="https://img.shields.io/badge/ResearchGate-Preprint_(Dec_2026)-00a388?style=flat-square&logo=researchgate&logoColor=white" alt="ResearchGate Preprint" />
  </a>
  <a href="https://creativecommons.org/licenses/by/4.0/">
    <img src="https://img.shields.io/badge/License-CC_BY_4.0-475569?style=flat-square" alt="License CC BY 4.0" />
  </a>
  <img src="https://img.shields.io/badge/Data-ANALISIS__RIIL__DEM__OSM__ERA5-1e6b4a?style=flat-square" alt="Data Status" />
  <img src="https://img.shields.io/badge/Engine-Rust_WASM_%2B_Vue_3-334155?style=flat-square&logo=rust&logoColor=white" alt="Tech Stack" />
</p>

<p>
  <a href="https://web-gis-settlement-spasial.vercel.app"><strong>Live WebGIS</strong></a> &nbsp;&middot;&nbsp;
  <a href="paper_ieee_webgis_lolak.pdf"><strong>IEEE Paper (PDF)</strong></a> &nbsp;&middot;&nbsp;
  <a href="https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly"><strong>ResearchGate</strong></a> &nbsp;&middot;&nbsp;
  <a href="https://doi.org/10.13140/RG.2.2.30684.01923"><strong>DOI</strong></a> &nbsp;&middot;&nbsp;
  <a href="README.md"><strong>Versi Indonesia</strong></a>
</p>

</div>

<p align="center">
  <img src="docs/ieee_paper/figures/fig5_webgis_ui.png" alt="Operational WebGIS interface showing Topographic and Satellite basemaps" width="100%" />
</p>
<p align="center">
  <sub><strong>Fig. 1.</strong> Operational Spatial Control WebGIS interface for Lolak District: (a) topographic basemap and (b) Esri/Maxar satellite imagery (default view) displaying the three PP No. 21/2021 spatial control zones and instant client-side Rust WebAssembly suitability lookup.</sub>
</p>

---

## Abstract

This repository provides the source code, open spatial datasets, and reproducible analytical pipeline supporting an interdisciplinary research collaboration between Informatics Engineering and Urban and Regional Planning at Sam Ratulangi University (2026).

We present an end-to-end, **zero-backend WebGIS** that translates reproducible open-source spatial analysis for all **26 villages in Lolak District (47,013.8 ha)** into an interactive site-suitability and spatial-control tool. Official Kemendagri village boundaries were combined with AWS Terrarium Digital Elevation Model data (~38.2 m resolution), OpenStreetMap footprints and networks (7,506 buildings inside district borders, 822 raw road segments, 43 waterways), and Open-Meteo ERA5 historical rainfall (2015 to 2024) to compute Nearest Neighbor Analysis (NNA) with 500 m edge-effect buffering, Multi-Ring Buffer orientation, indicative building density (KLT/KB), and an eight-parameter Land Capability Unit (SKL) overlay aligned with **Government Regulation (PP) No. 21 of 2021**.

The resulting **372 simplified zone polygons** (374.3 KB raw, 37.9 KB gzip) are served to a responsive bilingual (ID/EN) Vue 3 and Leaflet client embedding a pre-compiled **Rust WebAssembly** module (`geo 0.28`, `wasm-bindgen 0.2`) with pure JavaScript fallback. Explore the deployed application at **[web-gis-settlement-spasial.vercel.app](https://web-gis-settlement-spasial.vercel.app)** (defaults to satellite imagery with a fixed-map split scroll layout on mobile and narrow screens).

---

## Quick Links

| Resource | Link |
| :--- | :--- |
| Live WebGIS Deployment | [https://web-gis-settlement-spasial.vercel.app](https://web-gis-settlement-spasial.vercel.app) |
| ResearchGate Preprint | [researchgate.net/publication/420021422](https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly) |
| Permanent DOI (CC BY 4.0) | [https://doi.org/10.13140/RG.2.2.30684.01923](https://doi.org/10.13140/RG.2.2.30684.01923) |
| IEEE Conference Manuscript (6 pp.) | [`paper_ieee_webgis_lolak.pdf`](paper_ieee_webgis_lolak.pdf) |
| Analysis Summary Report | [`docs/hasil_analisis_lolak.md`](docs/hasil_analisis_lolak.md) |

---

## System Architecture

<p align="center">
  <img src="docs/ieee_paper/figures/fig1_architecture.png" alt="Four-layer WebGIS system architecture diagram" width="100%" />
</p>
<p align="center">
  <sub><strong>Fig. 2.</strong> Four-layer zero-backend architecture spanning open geospatial ingestion, reproducible Python/Colab analytics (with companion GEE script), client-side Rust WebAssembly evaluation, and static delivery over Vercel CDN.</sub>
</p>

| Layer | Technologies & Artifacts |
| :--- | :--- |
| **Open Data Sources** | Kemendagri `71.01.12` boundaries, AWS Terrarium DEM z12, OpenStreetMap Overpass API, Open-Meteo ERA5 |
| **Spatial Analytics** | `scripts/run_spatial_analysis_local.py` (Python, NumPy, SciPy `cKDTree`), companion `ggee-colab/` scripts |
| **Client Spatial Engine** | `rust-spatial/` (Rust `geo 0.28`, `serde`, `wasm-bindgen`) + pure JavaScript ray-casting fallback |
| **WebGIS Frontend** | Vue 3, TypeScript, Vite, Tailwind CSS, Leaflet, 7 bilingual tabs (ID/EN), vector SVG A4 print summary |
| **Static Hosting** | Vercel CDN serving `application/wasm` MIME headers (`vercel.json`), zero recurring database/server cost |

---

## Key Quantitative Findings

<p align="center">
  <img src="docs/ieee_paper/figures/fig2_lolak_map.png" alt="Three-tier spatial control map of Lolak District" width="66%" />
</p>
<p align="center">
  <sub><strong>Fig. 3.</strong> Three-tier spatial control map (372 polygons) across 26 villages of Lolak District overlaid with RDTR boundaries, major roads, and mapped waterways.</sub>
</p>

| Control Tier (PP No. 21/2021) | Polygons | Area (ha) | Share (%) | Primary Classification Basis |
| :--- | :---: | :---: | :---: | :--- |
| **Z1: Encouraged** | 109 | 10,380.2 | **22.1%** | High SKL, no hard constraints, aligned with spatial plan |
| **Z2: Restricted** | 169 | 5,710.5 | **12.1%** | Moderate SKL or requiring geotechnical and drainage review |
| **Z3: Strictly Controlled** | 94 | 30,922.9 | **65.8%** | Slope >40%, river setback <80 m, elevation <6 m, or low SKL |
| **Total** | **372** | **47,013.6** | **100.0%** | 0.2 ha rounding difference vs. village total (47,013.8 ha) |

<p align="center">
  <img src="docs/ieee_paper/figures/fig3_village_chart.png" alt="26-village control-zone share and Multi-Ring Buffer distribution" width="100%" />
</p>
<p align="center">
  <sub><strong>Fig. 4.</strong> (a) Area-share distribution of control tiers across all 26 villages (* denotes 12 RDTR villages) and (b) Multi-Ring Buffer proximity of 7,506 OSM buildings to roads and waterways.</sub>
</p>

### Analytical Highlights
- **RDTR vs. RTRW asymmetry:** the 12 RDTR villages (Perbup No. 26/2021) occupy only **15.6% of land area** (7,322.6 ha) yet contain **68.6% of mapped buildings** (5,150 units). Conversely, the 14 RTRW villages (Perda No. 2/2014) cover **84.4% of land area** (39,691.2 ha), with **72.6%** falling under strict control (Z3).
- **Literature cross-check:** the **65.8% Z3 share (30,922.9 ha)** closely corroborates Pilomonu et al. (2021), who reported ~**66% (31,080.7 ha)** of Lolak District as very low land capability.
- **Settlement pattern (NNA + Z-score, 500 m buffer):** among 21 villages with sufficient OSM samples, **20 exhibit clustered patterns** (*T* = 0.022 to 0.476; *Z* = -46.83 to -5.61) and **1 is random** (Labuan Uki, *T* = 0.905; *Z* = -0.77).
- **Infrastructure orientation (Multi-Ring Buffer):** **98.56%** of mapped buildings lie within 0 to 100 m of OSM roads, whereas **2.90%** sit within 0 to 100 m of mapped streams.
- **Topographic correlation:** Pearson correlation between mean village slope and strict-control share (Z3) is **r = 0.98**.

---

## Spatial Data Provenance (`ANALISIS_RIIL_DEM_OSM_ERA5`)

| Dataset | Source & License | Specifications | Role in Pipeline |
| :--- | :--- | :--- | :--- |
| 26 Village Boundaries (`71.01.12`) | Kemendagri via `cahyadsn/wilayah_boundaries` | Polygon/MultiPolygon, EPSG:4326 | Official extents (47,013.8 ha), clipping, RDTR/RTRW split |
| Elevation & Slope | AWS Open Data Terrarium DEM | 16 tiles, zoom 12 (~38.2 m/px) | Elevation, slope (%), >40% hard limit, TPI drainage proxy |
| Buildings, Roads, Rivers | OpenStreetMap Overpass API (ODbL) | 7,506 buildings (in Lolak), 822 road segments, 43 waterways | NNA, Z-score, KLT/KB, Multi-Ring Buffer, river setbacks |
| Rainfall (2015 to 2024) | Open-Meteo / ECMWF ERA5 | 5 sample stations (2,718.0 to 3,429.9 mm/yr) | IDW rainfall grid for 5% SKL weight |
| Spatial Plan Coverage | Perbup Bolmong 26/2021 & Perda 2/2014 | 12 RDTR villages & 14 RTRW villages | Plan attribution and PP No. 21/2021 guidance |

---

## Rust WebAssembly vs. JavaScript Benchmark

Deterministic benchmarks were measured in **Node.js v22.22.2** (median across 15 runs per batch size, seed `20260000 + n`) over all **372 zone polygons** (`zona_pengendalian_lolak.geojson`):

<p align="center">
  <img src="docs/ieee_paper/figures/fig4_benchmark.png" alt="Rust WebAssembly vs Pure JavaScript execution latency" width="68%" />
</p>
<p align="center">
  <sub><strong>Fig. 5.</strong> Median batch point-in-polygon execution latency comparing Rust WASM (`geo 0.28`, linear AABB scan) against pure JavaScript across 372 polygons.</sub>
</p>

| Batch Queries | Rust WASM (ms) | Pure JS (ms) | Hits (WASM / JS) | Parity |
| :---: | :---: | :---: | :---: | :---: |
| 100 | 0.143 | 0.115 | 62 / 62 | 100% match |
| 1,000 | 1.734 | 1.330 | 605 / 605 | 100% match |
| 5,000 | 8.150 | 6.111 | 3,079 / 3,079 | 100% match |
| 10,000 | 16.697 | 12.196 | 6,057 / 6,057 | 100% match |

- **Payload size:** `rust_spatial_bg.wasm` is **224.3 KiB** (69.0 KiB zlib / 70.7 kB Vite gzip); `zona_pengendalian_lolak.geojson` is **374.3 KiB** (37.9 KiB gzip).
- **Single-query latency:** initialization ~50.86 ms, GeoJSON load ~9.17 ms, mean single `check_location` call **0.0138 ms**.
- **Transparency note:** in this unindexed linear loop over 372 polygons, V8-compiled JavaScript outperforms Rust WASM by 1.24 to 1.37 times in batch mode. Rust WASM provides the foundation for future parcel-scale R-tree indexing (`rstar`), detailed in the **Future Work** tab.

---

## Limitations & Future Work

This study transparently distinguishes verified computational outputs from follow-up validation protocols (documented in the **Future Work** tab):
1. **Official agency layers:** hazard (`BPBD/InaRISK`), geology (`ESDM`), and soil (`BBSDLP`) factors currently rely on physical DEM/hydrology proxies pending formal shapefile access.
2. **Rural building coverage:** 5 villages (`Baturapa`, `Baturapa II`, `Buntalo Timur`, `Pinogaluman Timur`, `Sauk`) have zero mapped OSM buildings and should be supplemented with Google Open Buildings v3 or local surveys.
3. **Field ground check:** stratified random sampling (at least 50 GPS points per control zone, >=150 total) to compute Overall Accuracy (target >=85%) and Cohen's Kappa (target >=0.80).
4. **Usability evaluation (SUS) & mobile print verification:** 10-item System Usability Scale survey with 15 to 30 officials, planners, and residents (target >=68), plus hardware Android/iOS PDF print verification (`FR-08`).
5. **R-tree spatial indexing:** embedding `rstar` inside Rust WASM when expanding from village zoning to parcel-scale or regency-wide datasets.

---

## Repository Structure

```text
web-gis-settlement-spasial/
├── docs/
│   ├── hasil_analisis_lolak.md          # Spatial analysis summary tables
│   └── ieee_paper/                      # IEEE HTML/CSS source, figure generator, & PNG figures
├── ggee-colab/
│   ├── 01_gee_extract_lolak.js          # Companion Google Earth Engine script
│   └── 02_colab_nna_skl_overlay.ipynb   # Companion Google Colab notebook
├── rust-spatial/
│   ├── Cargo.toml                       # Rust dependencies (geo 0.28, serde, wasm-bindgen)
│   └── src/lib.rs                       # PIP query, setback distances, & batch benchmark
├── scripts/
│   └── run_spatial_analysis_local.py    # Reproducible DEM + OSM + ERA5 Python pipeline
├── public/data/
│   ├── zona_pengendalian_lolak.geojson  # 372 spatial control polygons (EPSG:4326)
│   ├── batas_26_desa_lolak.geojson      # Official 26-village Kemendagri borders (71.01.12)
│   ├── ringkasan_26_desa.json           # Per-village metrics & Multi-Ring Buffer summary
│   ├── osm_roads_lolak.geojson          # 76 major OSM road segments
│   └── osm_waterways_lolak.geojson      # 43 OSM waterways
├── src/
│   ├── components/                      # 7 UI panels, interactive map, mobile bottom sheet, SVG print map
│   ├── composables/                     # useWasmSpatial, useJsSpatial, useI18n (ID/EN)
│   └── wasm/                            # Pre-compiled Rust WASM bundle (for zero-Rust Vercel builds)
├── paper_ieee_webgis_lolak.pdf          # IEEE Conference Preprint (6 pages)
├── vercel.json                          # application/wasm MIME header & SPA rewrite
└── package.json
```

---

## Local Reproduction

```bash
# 1. Clone the repository and install dependencies
git clone https://github.com/Codift05/web-gis-settlement-spasial.git
cd web-gis-settlement-spasial
npm install

# 2. Start the development server
npm run dev

# 3. Type-check and build for production
npm run build

# 4. (Optional) Run Rust unit tests and rebuild WASM bindings
#    Requires: rustup target add wasm32-unknown-unknown & wasm-pack
cd rust-spatial && cargo test && cd ..
npm run wasm:build
```

**Geodetic Note:** Lolak District lies north of the equator (**0.65° to 0.92° N**, **123.86° to 124.11° E**). Companion GEE/Colab scripts use **`EPSG:32651` (WGS 84 / UTM Zone 51N)**, the local Python pipeline uses a local equirectangular metric projection centered at `0.80° N` (error <0.1% across ~30 km), and web GeoJSON artifacts are delivered in **`EPSG:4326`**.

---

## Authors & Affiliations

- **Miftahuddin S. Arsyad**  
  Informatics Engineering Program, Department of Electrical Engineering, Faculty of Engineering, Sam Ratulangi University, Manado, Indonesia  
  Email: [miftahsarsyad@gmail.com](mailto:miftahsarsyad@gmail.com) &middot; ORCID: [0009-0004-9767-3005](https://orcid.org/0009-0004-9767-3005)
- **Siti Rahma Daeng Palalo**  
  Urban and Regional Planning Program, Department of Architecture, Faculty of Engineering, Sam Ratulangi University, Manado, Indonesia

---

## Citation

**APA (7th Edition)**
```text
Arsyad, M. S., & Daeng Palalo, S. R. (2026). WebGIS-Based Settlement Spatial Analysis and
Control in Lolak District Using Open Geospatial Data and Rust WebAssembly. Preprint,
ResearchGate. https://doi.org/10.13140/RG.2.2.30684.01923
```

**BibTeX**
```bibtex
@misc{arsyad2026webgis,
  author       = {Arsyad, Miftahuddin S. and Daeng Palalo, Siti Rahma},
  title        = {WebGIS-Based Settlement Spatial Analysis and Control in Lolak District Using Open Geospatial Data and Rust WebAssembly},
  year         = {2026},
  month        = dec,
  publisher    = {ResearchGate},
  note         = {Preprint},
  doi          = {10.13140/RG.2.2.30684.01923},
  url          = {https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly}
}
```

---

## License & Disclaimer

The manuscript and documentation are shared under the [**Creative Commons Attribution 4.0 International (CC BY 4.0)**](https://creativecommons.org/licenses/by/4.0/) license. Derived road, building, and waterway features follow the **OpenStreetMap ODbL** license.

*Disclaimer: Spatial zoning outputs are indicative at the district and village scale for preliminary screening and academic research purposes, and do not replace official spatial utilization approval (KKPR) issued by the Bolaang Mongondow Regency Government.*

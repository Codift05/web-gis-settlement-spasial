# WebGIS Pengendalian Permukiman (Spatial Control WebGIS)

**Sistem Informasi Spasial Cek Kelayakan & Pengendalian Permukiman Kecamatan Lolak, Kabupaten Bolaang Mongondow**  
Arsitektur: Data Spasial Terbuka (Python / GEE / Colab) → **Vite + Vue 3 + Tailwind CSS + Leaflet + Rust WebAssembly (WASM)** → Vercel.

> English version: see [README.en.md](README.en.md).

---

## Publikasi Preprint & DOI

Naskah ilmiah untuk sistem ini telah dipublikasikan sebagai **Preprint** (lisensi **CC BY 4.0**, Desember 2026):

- **Judul:** *WebGIS-Based Settlement Spatial Analysis and Control in Lolak District Using Open Geospatial Data and Rust WebAssembly*
- **Penulis:**
  - **Miftahuddin S. Arsyad** — Teknik Informatika, Jurusan Teknik Elektro, Universitas Sam Ratulangi ([ORCID](https://orcid.org/0009-0004-9767-3005))
  - **Siti Rahma Daeng Palalo** — Perencanaan Wilayah dan Kota, Jurusan Arsitektur, Universitas Sam Ratulangi
- **DOI:** [`10.13140/RG.2.2.30684.01923`](https://doi.org/10.13140/RG.2.2.30684.01923)
- **ResearchGate:** [Halaman Publikasi Preprint](https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly)
- **File PDF:** [`paper_ieee_webgis_lolak.pdf`](paper_ieee_webgis_lolak.pdf) (format IEEE Conference, 6 halaman)

### Cara Mengutip

```text
Arsyad, M. S., & Daeng Palalo, S. R. (2026). WebGIS-Based Settlement Spatial
Analysis and Control in Lolak District Using Open Geospatial Data and Rust
WebAssembly. Preprint, ResearchGate. https://doi.org/10.13140/RG.2.2.30684.01923
```

---

## Status Data Spasial (`ANALISIS_RIIL_DEM_OSM_ERA5`)

Dataset aktif di `public/data/` dihasilkan secara lokal dan reproduksibel oleh `scripts/run_spatial_analysis_local.py` dari sumber terbuka riil:
- **Batas 26 desa Kemendagri (`71.01.12`)** seluas **47.013,8 ha** (`12` desa RDTR Perbup Bolmong No. 26/2021 = `7.322,6 ha`; `14` desa RTRW Perda No. 2/2014 = `39.691,2 ha`).
- **AWS Open Data Terrarium DEM** (zoom 12, `~38,2 m/px`, 16 tile) untuk elevasi, kelerengan (`%`), batas lereng `>40%`, dan proksi drainase TPI.
- **OpenStreetMap Overpass API (ODbL):** `7.506` bangunan di dalam batas 26 desa, `822` ruas jalan (`76` jalan utama ditampilkan), dan `43` sungai/aliran air.
- **Open-Meteo ERA5 Historical Archive (2015–2024):** 5 stasiun sampel (`2.718,0–3.429,9 mm/th`).

**Hasil utama:** `10.380,2 ha` (**22,1%**) Dapat Dilanjutkan (`Z1`), `5.710,5 ha` (**12,1%**) Dibatasi (`Z2`), dan `30.922,9 ha` (**65,8%**) Dikendalikan Ketat (`Z3`) dalam `372` poligon (`374,3 KB` / `37,9 KB` gzip).

*Catatan keterbatasan / saran lanjutan:* parameter rawan bencana lokal (`BPBD/InaRISK`), geologi (`ESDM`), dan jenis tanah (`BBSDLP`) masih memakai proksi fisik DEM/hidrologi; 5 desa pedalaman (`Baturapa`, `Baturapa II`, `Buntalo Timur`, `Pinogaluman Timur`, `Sauk`) belum memiliki bangunan terpetakan di OSM; validasi lapangan (*ground check* OA ≥ 85%, Kappa ≥ 0,80) dan survei SUS (≥ 68) didokumentasikan pada tab **Saran Lanjutan**.

---

## Struktur Repositori

```text
webGIS/
├── docs/
│   ├── hasil_analisis_lolak.md          # Ringkasan tabel hasil analisis spasial
│   └── ieee_paper/                      # Sumber HTML/CSS paper IEEE, script grafik, & figures
├── ggee-colab/
│   ├── 01_gee_extract_lolak.js          # Skrip pendamping Google Earth Engine
│   └── 02_colab_nna_skl_overlay.ipynb   # Notebook pendamping Google Colab
├── rust-spatial/
│   ├── Cargo.toml                       # wasm-bindgen, geo 0.28, serde, serde-wasm-bindgen
│   └── src/lib.rs                       # load_geojson, check_location, calc_nearest_distance, batch_check_locations
├── scripts/
│   └── run_spatial_analysis_local.py    # Pipeline Python riil DEM + OSM + ERA5
├── src/
│   ├── components/                      # MapCanvas, LayerControl, ResultCard, PrintMiniMap, VillageDashboard, VisualResults, DataSourcesPanel, MethodologyPanel, BenchmarkPanel, FutureWorkPanel, AboutTestingPanel
│   ├── composables/                     # useWasmSpatial.ts, useJsSpatial.ts, useI18n.ts
│   └── wasm/                            # Paket Rust WASM terkompilasi (di-commit untuk Vercel)
├── public/data/
│   ├── zona_pengendalian_lolak.geojson  # 372 poligon zona pengendalian (374,3 KB, EPSG:4326)
│   ├── batas_26_desa_lolak.geojson      # Batas resmi 26 desa Kemendagri
│   ├── ringkasan_26_desa.json           # Statistik agregat 26 desa
│   ├── osm_roads_lolak.geojson          # 76 ruas jalan utama OSM
│   └── osm_waterways_lolak.geojson      # 43 ruas sungai OSM
├── paper_ieee_webgis_lolak.pdf          # Preprint IEEE (6 halaman)
├── vercel.json                          # Header MIME application/wasm & SPA rewrite
└── package.json
```

---

## Catatan Geodesi

Kecamatan Lolak berada di utara khatulistiwa (**±0,65°–0,92° LU**, **123,86°–124,11° BT**). Skrip pendamping GEE/Colab memakai **`EPSG:32651` (WGS 84 / UTM Zone 51N)**, pipeline Python lokal memakai proyeksi ekuirektangular metrik di pusat `0,80° LU` (galat `<0,1%` pada ~30 km), dan keluaran GeoJSON WebGIS menggunakan **`EPSG:4326`**.

---

## Menjalankan Secara Lokal

```bash
# 1. Pasang dependensi frontend
npm install

# 2. (Opsional) Bangun ulang modul Rust WASM
#    Memerlukan: rustup target add wasm32-unknown-unknown & wasm-pack
npm run wasm:build

# 3. Jalankan server pengembangan
npm run dev

# 4. Build produksi (dipakai Vercel)
npm run build
```

---

*Disclaimer: Hasil aplikasi bersifat indikatif pada skala kecamatan/desa dan bukan pengganti persetujuan KKPR resmi Pemerintah Kabupaten Bolaang Mongondow.*

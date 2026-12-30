# WebGIS Pengendalian Permukiman (Spatial Control WebGIS)

**Sistem Informasi Spasial Cek Kelayakan & Pengendalian Permukiman Kecamatan Lolak, Kabupaten Bolaang Mongondow**  
Arsitektur: Cloud-GIS (Google Earth Engine + Google Colab) → **Vite + Vue 3 + Tailwind CSS + Leaflet + Rust WebAssembly (WASM)** → Vercel.

> Bahasa Inggris / English version: see [README.en.md](README.en.md).  
> Penelitian: *"Analisis Karakteristik dan Pengendalian Sebaran Permukiman Berbasis WebGIS di Kecamatan Lolak, Kabupaten Bolaang Mongondow"*  
> Peneliti: Miftahuddin S. Arsyad (Researcher & Software Engineer) & Siti Rahma Daeng Palalo (Urban & Regional Planning Researcher) — Sam Ratulangi University, 2026.

---

## Status Data Saat Ini (Transparansi Ilmiah)

File `public/data/zona_pengendalian_lolak.geojson` dan `public/data/ringkasan_26_desa.json` saat ini adalah **data prototipe awal (`PROTOTIPE_INDIKATIF_PRA_GEE`)** yang dibangun dari:
- Daftar resmi **26 desa Kecamatan Lolak** dan pembagian cakupan **RDTR Perbup Bolmong No. 26/2021 (12 desa)** vs **RTRW Perda No. 2/2014 (14 desa)**.
- Koordinat pusat (*centroid*) riil desa untuk partisi Voronoi tanpa *gap/overlap* internal.
- Skor SKL, nilai NNA ($T$, $Z$), KLT, KB, dan luas zona bersifat simulasi untuk pengujian UI, mesin Rust WASM, dan *benchmark* sistem.

**Mengganti dengan data riset final:** jalankan `ggee-colab/01_gee_extract_lolak.js` di Google Earth Engine, lalu proses di `ggee-colab/02_colab_nna_skl_overlay.ipynb`, kemudian timpa kedua file di `public/data/` (skema properti wajib sesuai PRD Bagian 5.2). Tidak ada perubahan kode frontend yang diperlukan.

---

## Struktur Repositori

```text
webGIS/
├── ggee-colab/
│   ├── 01_gee_extract_lolak.js          # Ekstraksi DEM, CHIRPS, Sentinel-2, Open Buildings v3
│   └── 02_colab_nna_skl_overlay.ipynb   # NNA (edge-effect 500 m), SKL, Overlay Tabel 3.4, Confusion Matrix
├── rust-spatial/
│   ├── Cargo.toml                       # wasm-bindgen, geo, serde, serde-wasm-bindgen, serde_json
│   └── src/lib.rs                       # load_geojson, check_location, calc_nearest_distance, batch_check_locations
├── scripts/
│   └── generate_prototype_data.py       # Generator data prototipe indikatif awal (Voronoi 26 desa)
├── src/
│   ├── components/                      # MapCanvas, LayerControl, ResultCard, VillageDashboard, MethodologyPanel, BenchmarkPanel
│   ├── composables/                     # useWasmSpatial.ts & useJsSpatial.ts (fallback + benchmark)
│   ├── types/spatial.ts
│   └── wasm/                            # Paket hasil kompilasi Rust WASM (commit ke Git untuk Vercel)
├── public/data/
│   ├── zona_pengendalian_lolak.geojson  # Poligon 3 zona pengendalian (< 5 MB, EPSG:4326)
│   └── ringkasan_26_desa.json           # Statistik agregat per desa
├── vercel.json                          # Header MIME application/wasm & konfigurasi SPA
└── package.json
```

---

## Catatan Geodesi Penting

Kecamatan Lolak berada di **±0,72°–0,90° LU** (utara khatulistiwa). Seluruh perhitungan metrik (luas, *buffer* 500 m, NNA, KLT/KB, *overlay*) di skrip GEE dan Colab menggunakan **`EPSG:32651` (WGS 84 / UTM Zone 51N)**, lalu dikonversi ke **`EPSG:4326`** saat diekspor ke WebGIS.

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

> **Pola Pre-compiled WASM untuk Vercel:** Commit folder `src/wasm/` hasil `npm run wasm:build` ke GitHub sehingga Vercel hanya menjalankan `npm run build` tanpa perlu memasang toolchain Rust.

---

## Protokol Pengujian & Validasi

1. **Akurasi Spasial (*Ground Check*):** ≥ 50 titik/kelas (*stratified random sampling*), *Confusion Matrix* di Colab (target OA ≥ 85%, Kappa ≥ 0,80).
2. **Black-Box Testing:** Uji skenario FR-01 s.d. FR-08 di laptop dan ponsel.
3. **Benchmark Rust WASM vs JS:** Jalankan langsung pada tab **Benchmark WASM** (100 / 1.000 / 5.000 kueri deterministik) dan salin tabel Markdown ke Bab IV.
4. **System Usability Scale (SUS):** 15–30 responden (target skor ≥ 68).

---

*Disclaimer: Hasil aplikasi bersifat indikatif pada skala kecamatan/desa dan bukan pengganti persetujuan KKPR resmi Pemerintah Kabupaten Bolaang Mongondow.*

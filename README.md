<div align="center">

<h1>WebGIS-Based Settlement Spatial Analysis and Control in Lolak District Using Open Geospatial Data and Rust WebAssembly</h1>

<p>
  <strong>Sistem Informasi Geografis Berbasis Web untuk Analisis Karakteristik dan Pengendalian Sebaran Permukiman</strong><br />
  Kecamatan Lolak, Kabupaten Bolaang Mongondow, Sulawesi Utara, Indonesia (26 Desa, 47.013,8 ha)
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
  <a href="https://web-gis-settlement-spasial.vercel.app"><strong>Aplikasi WebGIS</strong></a> &nbsp;&middot;&nbsp;
  <a href="paper_ieee_webgis_lolak.pdf"><strong>Naskah IEEE (PDF)</strong></a> &nbsp;&middot;&nbsp;
  <a href="https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly"><strong>ResearchGate</strong></a> &nbsp;&middot;&nbsp;
  <a href="https://doi.org/10.13140/RG.2.2.30684.01923"><strong>DOI</strong></a> &nbsp;&middot;&nbsp;
  <a href="README.en.md"><strong>English Version</strong></a>
</p>

</div>

<p align="center">
  <img src="docs/ieee_paper/figures/fig5_webgis_ui.png" alt="Antarmuka WebGIS Pengendalian Permukiman Kecamatan Lolak (Topografi dan Satelit)" width="100%" />
</p>
<p align="center">
  <sub><strong>Gambar 1.</strong> Antarmuka WebGIS operasional untuk Kecamatan Lolak: (a) peta dasar topografi dan (b) citra satelit Esri/Maxar (default aplikasi) dengan lapisan 3 zona pengendalian PP No. 21/2021 serta pemeriksaan kelayakan lokasi sisi klien berbasis Rust WebAssembly.</sub>
</p>

---

## Ringkasan Penelitian

Repositori ini merupakan luaran kode sumber, dataset terbuka, dan dokumentasi reproduksibel dari penelitian kolaboratif lintas disiplin antara Teknik Informatika dan Perencanaan Wilayah dan Kota, Universitas Sam Ratulangi (2026).

Penelitian ini mengembangkan arsitektur **WebGIS tanpa backend (zero-backend)** yang menerjemahkan analisis spasial terbuka untuk seluruh **26 desa di Kecamatan Lolak (47.013,8 ha)** ke dalam alat uji kelayakan lokasi interaktif. Data batas desa Kemendagri dipadukan dengan *Digital Elevation Model* (AWS Terrarium DEM, ~38,2 m), jejak bangunan dan jaringan jalan/sungai OpenStreetMap, serta curah hujan historis ECMWF ERA5 (2015 sampai 2024) guna menghitung *Nearest Neighbor Analysis* (NNA) dengan *buffer edge-effect* 500 m, *Multi-Ring Buffer*, kepadatan bangunan indikatif (KLT/KB), dan *overlay* 8 parameter Satuan Kemampuan Lahan (SKL) yang diselaraskan dengan **PP No. 21 Tahun 2021**.

Hasil akhir berupa **372 poligon zona pengendalian** (374,3 KB mentah, 37,9 KB gzip) yang disajikan langsung di browser dengan modul **Rust WebAssembly** (`geo 0.28`, `wasm-bindgen 0.2`) serta *fallback* JavaScript murni. Aplikasi dapat diakses gratis melalui **[web-gis-settlement-spasial.vercel.app](https://web-gis-settlement-spasial.vercel.app)** dan mendukung tampilan responsif desktop maupun ponsel (dengan peta tetap diam saat panel hasil digulir).

---

## Tautan Utama

| Sumber Daya | Tautan |
| :--- | :--- |
| Aplikasi WebGIS (Live) | [https://web-gis-settlement-spasial.vercel.app](https://web-gis-settlement-spasial.vercel.app) |
| Halaman Preprint ResearchGate | [researchgate.net/publication/420021422](https://www.researchgate.net/publication/420021422_WebGIS-Based_Settlement_Spatial_Analysis_and_Control_in_Lolak_District_Using_Open_Geospatial_Data_and_Rust_WebAssembly) |
| DOI Permanen (CC BY 4.0) | [https://doi.org/10.13140/RG.2.2.30684.01923](https://doi.org/10.13140/RG.2.2.30684.01923) |
| Naskah IEEE Conference (6 hal.) | [`paper_ieee_webgis_lolak.pdf`](paper_ieee_webgis_lolak.pdf) |
| Ringkasan Data & Audit | [`docs/hasil_analisis_lolak.md`](docs/hasil_analisis_lolak.md) |

---

## Arsitektur Sistem

<p align="center">
  <img src="docs/ieee_paper/figures/fig1_architecture.png" alt="Diagram Arsitektur Sistem WebGIS Pengendalian Permukiman" width="100%" />
</p>
<p align="center">
  <sub><strong>Gambar 2.</strong> Alur empat lapis dari akuisisi data geospasial terbuka, pemrosesan analitik Python/Colab (dengan skrip pendamping GEE), mesin spasial sisi klien Rust WebAssembly, hingga distribusi statis di Vercel CDN.</sub>
</p>

| Lapisan | Komponen Utama |
| :--- | :--- |
| **Sumber Data Terbuka** | Batas Kemendagri `71.01.12`, AWS Terrarium DEM z12, OpenStreetMap Overpass API, Open-Meteo ERA5 |
| **Pipeline Analitik** | `scripts/run_spatial_analysis_local.py` (Python, NumPy, SciPy `cKDTree`), skrip pendamping `ggee-colab/` |
| **Mesin Spasial Klien** | `rust-spatial/` (Rust `geo 0.28`, `serde`, `wasm-bindgen`) + *fallback* JavaScript Ray-Casting |
| **Antarmuka WebGIS** | Vue 3, TypeScript, Vite, Tailwind CSS, Leaflet, 7 tab dwibahasa (ID/EN), ekspor laporan A4 vektor SVG |
| **Hosting Statis** | Vercel CDN dengan header MIME `application/wasm` (`vercel.json`), biaya server berulang nol |

---

## Temuan Kuantitatif Utama

<p align="center">
  <img src="docs/ieee_paper/figures/fig2_lolak_map.png" alt="Peta Sebaran 3 Zona Pengendalian Kecamatan Lolak" width="66%" />
</p>
<p align="center">
  <sub><strong>Gambar 3.</strong> Peta klasifikasi 3 tingkat pengendalian ruang (372 poligon) pada 26 desa Kecamatan Lolak dengan garis batas RDTR, jalan utama, dan sungai OSM.</sub>
</p>

| Zona Pengendalian (PP No. 21/2021) | Jumlah Poligon | Luas (ha) | Porsi (%) | Keterangan Umum |
| :--- | :---: | :---: | :---: | :--- |
| **Z1: Dapat Dilanjutkan** (*Encouraged*) | 109 | 10.380,2 | **22,1%** | SKL Tinggi, tanpa kendala mutlak, selaras rencana ruang |
| **Z2: Dibatasi** (*Restricted*) | 169 | 5.710,5 | **12,1%** | SKL Sedang atau memerlukan kajian teknis dan drainase |
| **Z3: Dikendalikan Ketat** (*Strict Control*) | 94 | 30.922,9 | **65,8%** | Lereng >40%, sempadan sungai <80 m, elevasi <6 m, atau SKL Rendah |
| **Total** | **372** | **47.013,6** | **100,0%** | Selisih 0,2 ha terhadap total batas desa (47.013,8 ha) akibat pembulatan |

<p align="center">
  <img src="docs/ieee_paper/figures/fig3_village_chart.png" alt="Komposisi Zona 26 Desa dan Multi-Ring Buffer" width="100%" />
</p>
<p align="center">
  <sub><strong>Gambar 4.</strong> (a) Komposisi luas zona pengendalian pada seluruh 26 desa (* menandai 12 desa RDTR) dan (b) distribusi *Multi-Ring Buffer* untuk 7.506 bangunan OSM terhadap jalan dan sungai.</sub>
</p>

### Sorotan Analisis Spasial
- **Ketimpangan cakupan RDTR dan RTRW:** 12 desa berstatus RDTR (Perbup Bolmong No. 26/2021) hanya mencakup **15,6% luas wilayah** (7.322,6 ha) tetapi menampung **68,6% bangunan terpetakan** (5.150 unit). Sebaliknya, 14 desa RTRW (Perda No. 2/2014) mencakup **84,4% luas** (39.691,2 ha) dengan **72,6%** lahannya berada pada Zona Kendali Ketat (Z3).
- **Validasi silang literatur:** proporsi Zona 3 sebesar **65,8% (30.922,9 ha)** sangat selaras dengan studi kemampuan lahan sebelumnya oleh Pilomonu et al. (2021) yang melaporkan ~**66% (31.080,7 ha)** wilayah Kecamatan Lolak berkemampuan lahan sangat rendah.
- **Pola sebaran bangunan (NNA + Uji Z, *buffer* 500 m):** dari 21 desa yang memiliki data bangunan OSM memadai, **20 desa mengelompok** (*T* = 0,022 sampai 0,476; *Z* = -46,83 sampai -5,61) dan **1 desa acak** (Labuan Uki, *T* = 0,905; *Z* = -0,77).
- **Orientasi jaringan (*Multi-Ring Buffer*):** **98,56%** bangunan berada dalam radius 0 sampai 100 m dari jaringan jalan OSM, sedangkan **2,90%** berada dalam radius 0 sampai 100 m dari sungai terpetakan.
- **Korelasi lereng terhadap kendali ketat:** korelasi Pearson antara rata-rata kemiringan lereng desa dan persentase Zona 3 mencapai **r = 0,98**.

---

## Sumber Data Spasial (`ANALISIS_RIIL_DEM_OSM_ERA5`)

| Dataset | Sumber & Lisensi | Spesifikasi | Peran dalam Analisis |
| :--- | :--- | :--- | :--- |
| Batas 26 Desa (`71.01.12`) | Kemendagri via `cahyadsn/wilayah_boundaries` | Polygon/MultiPolygon, EPSG:4326 | Luas desa (47.013,8 ha), klip wilayah, pembagian RDTR/RTRW |
| Elevasi & Kemiringan | AWS Open Data Terrarium DEM | 16 tile zoom 12 (~38,2 m/px) | Elevasi, lereng (%), pembatas >40%, proksi drainase TPI |
| Bangunan, Jalan, Sungai | OpenStreetMap Overpass API (ODbL) | 7.506 bangunan (dalam Lolak), 822 ruas jalan, 43 sungai | NNA, Uji Z, KLT/KB, Multi-Ring Buffer, sempadan sungai |
| Curah Hujan (2015 sampai 2024) | Open-Meteo / ECMWF ERA5 | 5 stasiun sampel (2.718,0 sampai 3.429,9 mm/th) | Interpolasi IDW untuk bobot 5% SKL |
| Dokumen Tata Ruang | Perbup Bolmong 26/2021 & Perda 2/2014 | 12 desa RDTR & 14 desa RTRW | Atribusi rencana dan instrumen PP No. 21/2021 |

---

## Benchmark Rust WebAssembly vs JavaScript

Pengukuran deterministik dijalankan pada **Node.js v22.22.2** (median dari 15 kali eksekusi per ukuran sampel, *seed* `20260000 + n`) terhadap **372 poligon zona riil** (`zona_pengendalian_lolak.geojson`):

<p align="center">
  <img src="docs/ieee_paper/figures/fig4_benchmark.png" alt="Perbandingan Waktu Eksekusi Rust WASM vs JavaScript" width="68%" />
</p>
<p align="center">
  <sub><strong>Gambar 5.</strong> Perbandingan median latensi eksekusi *batch point-in-polygon* antara Rust WASM (`geo 0.28`, linear AABB scan) dan JavaScript murni pada 372 poligon.</sub>
</p>

| Jumlah Kueri | Rust WASM (ms) | JavaScript Murni (ms) | Jumlah *Hit* (WASM / JS) | Paritas |
| :---: | :---: | :---: | :---: | :---: |
| 100 | 0,143 | 0,115 | 62 / 62 | 100% identik |
| 1.000 | 1,734 | 1,330 | 605 / 605 | 100% identik |
| 5.000 | 8,150 | 6,111 | 3.079 / 3.079 | 100% identik |
| 10.000 | 16,697 | 12,196 | 6.057 / 6.057 | 100% identik |

- **Ukuran payload:** `rust_spatial_bg.wasm` berukuran **224,3 KiB** (69,0 KiB zlib / 70,7 kB Vite gzip); `zona_pengendalian_lolak.geojson` berukuran **374,3 KiB** (37,9 KiB gzip).
- **Latensi kueri tunggal:** inisialisasi ~50,86 ms, muat GeoJSON ~9,17 ms, rata-rata satu klik `check_location` **0,0138 ms**.
- **Catatan transparansi:** pada *loop* linear tanpa indeks spasial (372 poligon), kompilator JIT V8 JavaScript berjalan 1,24 sampai 1,37 kali lebih cepat pada mode *batch*. Keunggulan Rust WASM disiapkan untuk ekspansi skala persil menggunakan indeks R-tree (`rstar`) sebagaimana dijelaskan pada tab **Saran Lanjutan**.

---

## Keterbatasan & Saran Penelitian Lanjutan

Penelitian ini secara transparan memisahkan hasil yang telah terverifikasi dari rekomendasi pengembangan selanjutnya (tersedia lengkap di tab **Saran Lanjutan** pada aplikasi):
1. **Integrasi data resmi instansi:** lapisan bahaya bencana (`BPBD/InaRISK`), kestabilan geologi (`ESDM`), dan kepekaan tanah (`BBSDLP`) saat ini menggunakan proksi fisik DEM/hidrologi terbuka.
2. **Cakupan bangunan pedalaman:** 5 desa (`Baturapa`, `Baturapa II`, `Buntalo Timur`, `Pinogaluman Timur`, `Sauk`) belum memiliki tapak bangunan di OSM dan disarankan dilengkapi melalui Google Open Buildings v3 atau survei desa.
3. **Validasi lapangan (*Ground Check*):** *stratified random sampling* minimal 50 titik GPS per kelas zona (>=150 titik) untuk menghasilkan *Overall Accuracy* (target >=85%) dan Koefisien Kappa (target >=0,80).
4. **Evaluasi ketergunaan (SUS) & uji cetak perangkat asli:** kuesioner *System Usability Scale* pada 15 sampai 30 aparat desa/perencana/warga (target >=68) serta verifikasi cetak PDF FR-08 pada browser Android/iOS.
5. **Indeks spasial R-tree (`rstar`):** optimasi pencarian skala kabupaten atau bidang tanah persil di dalam modul Rust WASM.

---

## Struktur Repositori

```text
web-gis-settlement-spasial/
├── docs/
│   ├── hasil_analisis_lolak.md          # Tabel ringkasan hasil analisis spasial
│   └── ieee_paper/                      # Sumber naskah IEEE, skrip grafik, & publikasi figur
├── ggee-colab/
│   ├── 01_gee_extract_lolak.js          # Skrip pendamping Google Earth Engine
│   └── 02_colab_nna_skl_overlay.ipynb   # Notebook pendamping Google Colab
├── rust-spatial/
│   ├── Cargo.toml                       # Dependensi Rust (geo 0.28, serde, wasm-bindgen)
│   └── src/lib.rs                       # Mesin spasial PIP, jarak sempadan, & batch query
├── scripts/
│   └── run_spatial_analysis_local.py    # Pipeline reproduksibel DEM + OSM + ERA5
├── public/data/
│   ├── zona_pengendalian_lolak.geojson  # 372 poligon zona pengendalian (EPSG:4326)
│   ├── batas_26_desa_lolak.geojson      # Batas resmi 26 desa Kemendagri (71.01.12)
│   ├── ringkasan_26_desa.json           # Statistik agregat per desa & Multi-Ring Buffer
│   ├── osm_roads_lolak.geojson          # 76 ruas jalan utama OSM
│   └── osm_waterways_lolak.geojson      # 43 aliran sungai OSM
├── src/
│   ├── components/                      # 7 panel UI, peta interaktif, bottom sheet mobile, cetak SVG
│   ├── composables/                     # useWasmSpatial, useJsSpatial, useI18n (ID/EN)
│   └── wasm/                            # Paket Rust WASM terkompilasi (siap deploy Vercel)
├── paper_ieee_webgis_lolak.pdf          # Preprint naskah IEEE Conference (6 halaman)
├── vercel.json                          # Header MIME application/wasm & SPA rewrite
└── package.json
```

---

## Reproduksi Lokal

```bash
# 1. Klon repositori dan pasang dependensi
git clone https://github.com/Codift05/web-gis-settlement-spasial.git
cd web-gis-settlement-spasial
npm install

# 2. Jalankan server pengembangan
npm run dev

# 3. Verifikasi tipe dan build produksi
npm run build

# 4. (Opsional) Uji unit dan kompilasi ulang Rust WASM
#    Memerlukan: rustup target add wasm32-unknown-unknown & wasm-pack
cd rust-spatial && cargo test && cd ..
npm run wasm:build
```

**Catatan Geodesi:** Kecamatan Lolak terletak di utara khatulistiwa (**0,65° sampai 0,92° LU**, **123,86° sampai 124,11° BT**). Skrip pendamping GEE/Colab memakai **`EPSG:32651` (WGS 84 / UTM Zone 51N)**, pipeline Python lokal memakai proyeksi ekuirektangular metrik berpusat di `0,80° LU` (galat <0,1% pada rentang ~30 km), dan data keluaran WebGIS menggunakan **`EPSG:4326`**.

---

## Penulis & Afiliasi

- **Miftahuddin S. Arsyad**  
  Program Studi Teknik Informatika, Jurusan Teknik Elektro, Fakultas Teknik, Universitas Sam Ratulangi, Manado, Indonesia  
  Email: [miftahsarsyad@gmail.com](mailto:miftahsarsyad@gmail.com) &middot; ORCID: [0009-0004-9767-3005](https://orcid.org/0009-0004-9767-3005)
- **Siti Rahma Daeng Palalo**  
  Program Studi Perencanaan Wilayah dan Kota, Jurusan Arsitektur, Fakultas Teknik, Universitas Sam Ratulangi, Manado, Indonesia

---

## Cara Mengutip

**APA (Edisi ke-7)**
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

## Lisensi & Penafian

Naskah penelitian dan dokumentasi tersedia di bawah lisensi [**Creative Commons Attribution 4.0 International (CC BY 4.0)**](https://creativecommons.org/licenses/by/4.0/). Data turunan jalan, bangunan, dan sungai mematuhi lisensi **OpenStreetMap ODbL**.

*Penafian: Seluruh hasil zonasi pada aplikasi ini bersifat indikatif pada skala kecamatan/desa untuk keperluan penapisan awal dan penelitian akademik, serta bukan pengganti dokumen persetujuan Kesesuaian Kegiatan Pemanfaatan Ruang (KKPR) resmi dari Pemerintah Kabupaten Bolaang Mongondow.*

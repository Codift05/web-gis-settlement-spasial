# Product Requirements Document (PRD)

## WebGIS Pengendalian Sebaran Permukiman Berbasis Cloud-GIS dan Rust WebAssembly — Kecamatan Lolak, Kabupaten Bolaang Mongondow

| Atribut | Keterangan |
| :--- | :--- |
| **Nama Produk** | **Si-Lolak WebGIS** (Sistem Informasi Spasial Cek Kelayakan & Pengendalian Permukiman Kecamatan Lolak) |
| **Penulis / Peneliti** | Siti Rahma Daeng Palalo (NIM `230211050039`) |
| **Afiliasi** | Program Studi Perencanaan Wilayah dan Kota, Jurusan Arsitektur, Fakultas Teknik, Universitas Sam Ratulangi (UNSRAT), 2026 |
| **Versi Dokumen** | v1.0 (Selaras Bab I–III Proposal Revisi & Standar Publikasi SINTA 4–5) |
| **Arsitektur Utama** | Google Earth Engine (GEE) + Google Colab (Python) → Hybrid Vite/Nuxt + Rust WebAssembly (WASM) + MapLibre/Leaflet → Vercel |
| **Target Publikasi** | Jurnal Nasional Terakreditasi **minimal SINTA 4** (mengacu pembaruan Permendiktisaintek No. 9 Tahun 2026 tentang sistem peringkat SINTA 1–4; tetap kompatibel dengan jurnal SINTA 5 eksisting) |

---

## 1. Ringkasan Eksekutif & Tujuan Produk

**Si-Lolak WebGIS** adalah aplikasi pemetaan interaktif berbasis browser (*client-side WebGIS*) yang berfungsi sebagai luaran operasional dari penelitian *"Analisis Karakteristik dan Pengendalian Sebaran Permukiman Berbasis WebGIS di Kecamatan Lolak, Kabupaten Bolaang Mongondow"*.

Alih-alih berhenti pada peta statis PDF yang sulit digunakan aparat desa atau masyarakat di lapangan, produk ini mengubah hasil analisis Perencanaan Wilayah dan Kota (PWK)—meliputi pola sebaran permukiman, daya dukung fisik lahan (8 parameter SKL), keselarasan terhadap RDTR (12 desa) dan RTRW (14 desa), serta arahan pengendalian PP No. 21 Tahun 2021—menjadi layanan **"Cek Kelayakan Lokasi Mandiri"** yang dapat diakses gratis melalui ponsel maupun laptop di Vercel.

Seluruh rantai pengolahan data dilakukan **100% di cloud/browser** menggunakan data *open-source* (Google Earth Engine dan Google Colab) tanpa ketergantungan software GIS desktop berbayar, sementara komputasi spasial di sisi klien dijalankan oleh modul **Rust WebAssembly (WASM)** di dalam kerangka kerja **Vite/Nuxt** untuk menghasilkan kinerja tinggi dan nilai kebaruan (*novelty*) yang memenuhi standar jurnal terakreditasi SINTA 4–5.

---

## 2. Masalah, Celah Penelitian (*Research Gap*), dan Kebaruan (*Novelty*)

### 2.1 Masalah Lapangan & Kebijakan

Kecamatan Lolak (26 desa, 34.179 jiwa atau 13,28% penduduk Kabupaten Bolaang Mongondow; BPS, 2025) menghadapi tekanan pertumbuhan lahan terbangun sebesar **+664,7 ha** (2009–2021) akibat proyek strategis (pabrik semen Solog dan Bendungan Lolak di Pindol), sementara **66% wilayahnya (31.080,7 ha)** memiliki daya dukung lahan sangat rendah, **64%** rawan erosi tinggi, dan **68%** berpotensi bencana tinggi (Pilomonu et al., 2021), disertai ketimpangan PSU (Lauma et al., 2021). Di sisi regulasi, Kabupaten Bolaang Mongondow belum memiliki Perda RP3KP (UU No. 1/2011), sedangkan RDTR Kawasan Perkotaan Lolak 2021–2041 (Perbup No. 26/2021, 4.062,85 ha) baru mencakup 12 desa (4 penuh, 8 sebagian), sementara 14 desa lainnya masih mengacu pada RTRW 2014–2034 (Perda No. 2/2014).

### 2.2 Kebaruan (*Novelty*) untuk Lolos Review SINTA 4–5

Agar naskah penelitian tidak dianggap sekadar mengulang studi Pilomonu et al. (2021), penelitian dan produk ini menonjolkan **tiga lapis kebaruan terukur**:

1. **Kebaruan Substansi PWK:** Memadukan karakteristik spasial permukiman eksisting (NNA + Uji $Z$ dengan koreksi *edge-effect* 500 m, KLT/KB, *multi-ring buffer*), daya dukung SKL, dan evaluasi keselarasan lintas-dokumen (RDTR 12 desa + RTRW 14 desa) hingga menghasilkan deliniasi operasional **3 tingkat pengendalian ruang** beserta instrumen **PP No. 21 Tahun 2021** pada skala indikatif per desa.
2. **Kebaruan Metodologi Pengolahan (*Cloud-GIS*):** Menggunakan alur kerja komputasi awan terbuka (*Google Earth Engine* + *Google Colab*) yang 100% *reproducible* dan bebas lisensi perangkat lunak desktop, lengkap dengan validasi lapangan (*stratified random sampling* $\ge 50$ titik/kelas, *Confusion Matrix* OA $\ge 85\%$ & Kappa).
3. **Kebaruan Teknologi Diseminasi (*Rust WASM WebGIS*):** Menerapkan arsitektur *Hybrid Static WebGIS* (Vite/Nuxt + Rust WebAssembly via `wasm-pack` + Vercel) tanpa server/database berbayar, disertai pengujian performa komputasi spasial (Rust WASM vs. JavaScript murni) dan uji ketergunaan (*System Usability Scale*).

---

## 3. Target Pengguna (*User Personas*)

| Persona | Kebutuhan Utama | Manfaat Langsung dari Si-Lolak WebGIS |
| :--- | :--- | :--- |
| **Aparat Desa & Kecamatan Lolak** | Mengecek cepat apakah rencana pembangunan rumah/lahan di desanya masuk zona aman, dibatasi, atau rawan bencana | Cukup klik titik di peta atau masukkan koordinat GPS lewat HP; langsung keluar status zona dan arahan KKPR/mitigasi |
| **Perencana / DPUPR & Bappeda Bolmong** | Memantau rekap 26 desa (termasuk 14 desa non-RDTR) untuk prioritas pengendalian ruang dan penyusunan RP3KP | Mengakses dashboard rekapitulasi luas/persentase 3 zona pengendalian, KLT/KB, dan pola NNA per desa |
| **Masyarakat / Pemohon Lahan** | Mengetahui gambaran awal kelayakan fisik lahan dan keselarasan tata ruang sebelum membangun | Mendapat informasi indikatif gratis dan transparan beserta catatan *disclaimer* bahwa keputusan resmi tetap melalui KKPR |
| **Dosen Penguji & Reviewer Jurnal** | Memverifikasi transparansi data, metode, serta nilai guna aplikasi dari penelitian | Dapat mencoba langsung demo via tautan Vercel / QR Code dan meninjau panel metodologi SKL & PP No. 21/2021 |

---

## 4. Arsitektur Sistem *End-to-End* (100% Browser + Vercel)

Sistem dirancang dengan arsitektur **4 lapis tanpa backend berbayar (*serverless/static-first*)**:

| Lapis | Platform / Teknologi | Peran Utama | Biaya |
| :--- | :--- | :--- | :--- |
| **1. Ekstraksi Data Spasial** | Google Earth Engine (GEE) | Mengambil dataset *open-source* (Google Open Buildings v3, Sentinel-2, Copernicus DEM 30 m, CHIRPS) + unggah aset lokal (batas 26 desa, RDTR, RTRW, InaRISK/BIG) → ekspor `.geojson` ke Google Drive | Gratis (Akademik) |
| **2. Analitik PWK & Pengemasan Data** | Google Colab (Python: `geopandas`, `shapely`, `scipy`, `scikit-learn`) | Menghitung NNA + Uji $Z$ (*buffer* 500 m), KLT, KB, *multi-ring buffer*, *overlay* 3 lapis (UTM Zona 51N / EPSG:32751), klasifikasi Tabel 3.4, *Confusion Matrix* + Kappa, dan *simplify* geometri → `zona_pengendalian_lolak.geojson` (< 5 MB, EPSG:4326) | Gratis |
| **3. Mesin Komputasi Klien & UI WebGIS** | **Hybrid Nuxt 3 / Vite + Vue 3** + Tailwind CSS + MapLibre GL JS (atau Leaflet.js) + **Rust WASM** (`geo`, `wasm-bindgen`) | Merender peta interaktif, menjalankan uji titik-dalam-poligon (*point-in-polygon*) & perhitungan jarak sempadan secara *real-time* di browser lewat modul `.wasm` terkompilasi | Gratis (*Open-Source*) |
| **4. Hosting & CI/CD** | GitHub + **Vercel (Hobby Plan)** | Hosting statis HTTPS cepat dengan *auto-deploy* setiap kali file `.geojson` atau UI diperbarui; mendukung MIME `application/wasm` bawaan | Gratis |

### 4.1 Strategi Build & Deploy Rust WASM di Vercel (Anti-Gagal)

Karena lingkungan *build* bawaan Vercel berfokus pada Node.js, proyek menggunakan **Pola Pre-compiled WASM**:

1. Modul `rust-spatial/` dikompilasi menggunakan `wasm-pack build --target web` (dapat dijalankan di lokal atau **GitHub Codespaces** di browser) menghasilkan paket `src/wasm/` (`.wasm` + `.js` + `.d.ts`).
2. Paket `src/wasm/` ikut di-commit ke repositori GitHub.
3. Saat repositori dihubungkan ke Vercel, Vercel cukup menjalankan `npm run build` (build Vite/Nuxt standar) dalam \~15–20 detik tanpa perlu menginstal *toolchain* Rust di server Vercel.

### 4.2 Struktur Repositori Proyek

```text
webgis-lolak/
├── ggee-colab/                         # Dokumentasi skrip riset (untuk reproducibility SINTA)
│   ├── 01_gee_extract_lolak.js         # Skrip GEE ekstraksi DEM, CHIRPS, Open Buildings
│   └── 02_colab_nna_skl_overlay.ipynb  # Notebook Colab: NNA, SKL, Overlay, Confusion Matrix
├── rust-spatial/                       # Sumber kode mesin spasial Rust
│   ├── Cargo.toml                      # Dependensi: wasm-bindgen, geo, serde, serde-wasm-bindgen
│   └── src/lib.rs                      # Fungsi check_location(lat, lon) & calc_nearest_distance()
├── src/                                # (Atau pages/ & components/ jika memakai Nuxt 3)
│   ├── wasm/                           # Output build `wasm-pack` (ikut di-push ke Vercel)
│   ├── components/
│   │   ├── MapCanvas.client.vue        # Peta interaktif MapLibre/Leaflet + basemap satelit/OSM
│   │   ├── LayerControl.vue            # Sakelar layer (3 Zona, SKL, RDTR 12 desa, RTRW 14 desa)
│   │   ├── ResultCard.vue              # Kartu hasil klik titik & rekomendasi PP No. 21/2021
│   │   └── VillageDashboard.vue        # Tabel & grafik ringkasan 26 desa (KLT, KB, NNA)
│   └── composables/
│       └── useWasmSpatial.ts           # Inisialisasi WASM + pengukuran waktu eksekusi (benchmark)
├── public/
│   └── data/
│       ├── zona_pengendalian_lolak.geojson  # Poligon final hasil overlay + Tabel 3.4 (< 5 MB)
│       └── ringkasan_26_desa.json           # Statistik agregat per desa (NNA, Z, KLT, KB, luas zona)
├── package.json
└── README.md                           # Panduan reproduksi & tautan DOI/publikasi
```

---

## 5. Spesifikasi Data Spasial & Keselarasan Metodologi Bab III

### 5.1 Pemetaan 3 Tujuan Penelitian ke Pipeline Digital

| Tujuan Penelitian | Variabel & Parameter Utama | Pengolahan di GEE / Colab | Representasi di WebGIS |
| :--- | :--- | :--- | :--- |
| **Tujuan 1:** Karakteristik Sebaran Permukiman | Pola sebaran: NNA ($T = J_u/J_h$), Uji $Z$ ($\alpha = 5\%$, \$ | Z | \> 1{,}96\$, *edge-effect buffer* 500 m); Kepadatan: KLT & KB (>200 unit/ha Permen PUPR 02/2016); Orientasi: *multi-ring buffer* (0–100, 100–250, 250–500, >500 m) ke jalan, sungai, pantai |
| **Tujuan 2:** Daya Dukung Fisik Lahan & Keselarasan Ruang | 8 parameter SKL berbobot 100% (lereng 20% + pembatas >40%, rawan longsor/banjir 20% + pembatas rawan tinggi, kestabilan lereng/fondasi 15%, TBE 10%, tanah 10%, drainase 10%, penggunaan lahan 10%, curah hujan 5%) + kawasan lindung/sempadan; *Overlay* 3 lapis vs RDTR (12 desa) & RTRW (14 desa) | GEE: skoring raster SKL; Colab: *overlay* vektor UTM 51N menghasilkan 4 kategori keselarasan ruang & kelas daya dukung | Layer *toggle* Daya Dukung SKL dan Batas Cakupan RDTR (12 desa) vs RTRW (14 desa) |
| **Tujuan 3:** Arahan Pengendalian Sebaran Permukiman | Matriks Keputusan Pengendalian (Tabel 3.4) → 3 kelas zona (*Dapat Dilanjutkan / Zona yang Didorong*, *Dibatasi / Zona Kendali Sedang*, *Dikendalikan Ketat / Zona Kendali Ketat*) + instrumen PP No. 21/2021 (KKPR, insentif–disinsentif, sanksi administratif, mitigasi) | Colab: klasifikasi otomatis poligon hasil *overlay* ke 3 kelas zona + ekspor `.geojson` terkompresi | Layer utama berkode warna (Hijau / Kuning / Merah) + fitur interaktif **"Cek Kelayakan Lokasi Mandiri"** via Rust WASM |

### 5.2 Skema Properti Minimum `zona_pengendalian_lolak.geojson`

Setiap *feature* poligon di dalam file GeoJSON wajib memuat properti berikut agar dapat dibaca secara presisi oleh modul Rust WASM dan ditampilkan di `ResultCard.vue`:

| Field | Tipe Data | Contoh Nilai |
| :--- | :--- | :--- |
| `id_zona` | `string` | `"LLK-014-Z3"` |
| `nama_desa` | `string` | `"Motabang"` |
| `basis_rencana` | `string` | `"RDTR (Perbup 26/2021)"` atau `"RTRW (Perda 2/2014)"` |
| `kelas_skl` | `string` | `"Rendah"` / `"Sedang"` / `"Tinggi"` |
| `kendala_mutlak` | `string` | `"Tidak Ada"` / `"Lereng >40%"` / `"Rawan Banjir Tinggi"` / `"Sempadan Sungai"` |
| `status_keselarasan` | `string` | `"Selaras"` / `"Selaras Bersyarat"` / `"Tidak Selaras"` / `"Konflik Kawasan Lindung"` |
| `tingkat_kendali` | `string` | `"Dapat Dilanjutkan"` / `"Dibatasi"` / `"Dikendalikan Ketat"` |
| `kategori_pp21` | `string` | `"Zona yang Didorong"` / `"Zona Kendali Tingkat Sedang"` / `"Zona Kendali Ketat"` |
| `arahan_instrumen` | `string` | Ringkasan rekomendasi KKPR, insentif–disinsentif, sanksi, atau mitigasi struktural/nonstruktural |

---

## 6. Kebutuhan Fungsional (*Functional Requirements*)

| Kode | Fitur | Deskripsi Fungsional | Prioritas |
| :--- | :--- | :--- | :--- |
| **FR-01** | **Peta Interaktif 3 Zona Pengendalian** | Menampilkan poligon 3 tingkat pengendalian Kecamatan Lolak di atas *basemap* satelit dan OpenStreetMap dengan legenda yang jelas, tombol zoom, skala, dan penunjuk arah utara | Wajib (P0) |
| **FR-02** | **Cek Kelayakan Lokasi Mandiri (Klik Peta & Input GPS)** | Pengguna dapat mengklik titik mana saja di peta, memasukkan koordinat Latitude/Longitude manual, atau menekan tombol *"Gunakan Lokasi Saya"* (Geolocation API) untuk mengecek status lokasi | Wajib (P0) |
| **FR-03** | **Mesin Evaluasi Spasial Rust WASM** | Memproses titik uji `(lat, lon)` di sisi browser menggunakan modul Rust WASM (*point-in-polygon* + identifikasi jarak sempadan terdekat) dan mengembalikan hasil JSON lengkap beserta catatan waktu eksekusi (ms) | Wajib (P0) |
| **FR-04** | **Kartu Hasil & Arahan PP No. 21/2021** | Menampilkan kartu hasil terstruktur: Nama Desa, Basis Rencana (RDTR/RTRW), Kelas SKL, Kendala Mutlak, Status Keselarasan, Tingkat Pengendalian, Arahan Instrumen PP No. 21/2021, dan *disclaimer* skala indikatif | Wajib (P0) |
| **FR-05** | **Kontrol Layer & Transparansi** | Pengguna dapat menyalakan/mematikan layer (Zona Pengendalian, Batas 26 Desa, Cakupan RDTR 12 Desa vs RTRW 14 Desa, Daya Dukung SKL) dan mengatur opasitas poligon | Wajib (P0) |
| **FR-06** | **Dashboard Rekap 26 Desa** | Menyediakan tabel dan grafik ringkas per desa (nilai NNA $T$, Uji $Z$, KLT, KB, serta persentase luas 3 zona pengendalian) dengan fitur pencarian dan klik desa untuk *zoom-to-village* | Penting (P1) |
| **FR-07** | **Panel Metodologi & Referensi Regulasi** | Menyajikan ringkasan transparan bobot 8 parameter SKL (100%), Tabel 3.4 Matriks Keputusan Pengendalian, dasar hukum (UU 26/2007, UU 1/2011, PP 21/2021, Perda 2/2014, Perbup 26/2021), dan nilai akurasi *ground check* (OA & Kappa) | Penting (P1) |
| **FR-08** | **Ekspor / Cetak Ringkasan Cek Lokasi** | Menyediakan tombol cetak (*Print / Save as PDF*) dari kartu hasil pengecekan satu titik koordinat sebagai lampiran konsultasi awal di kantor desa | Opsional (P2) |

---

## 7. Kebutuhan Non-Fungsional (*Non-Functional Requirements*)

| Kategori | Target Kuantitatif / Standar |
| :--- | :--- |
| **Performa Komputasi Spasial** | Waktu eksekusi *point-in-polygon* Rust WASM **< 10 ms** per klik pada dataset penuh Kecamatan Lolak |
| **Ukuran Aset & Kecepatan Muat** | Ukuran `zona_pengendalian_lolak.geojson` **< 5 MB** (setelah *simplify* & kompresi Brotli/Gzip otomatis Vercel); *First Contentful Paint* (FCP) **< 2,5 detik** pada koneksi 4G |
| **Akurasi Geospasial** | Seluruh analisis luas, buffer, dan NNA dihitung pada proyeksi metrik **WGS 84 / UTM Zone 51N (EPSG:32751)** sebelum dikonversi ke **WGS 84 (EPSG:4326)** untuk visualisasi WebGIS |
| **Responsivitas & Aksesibilitas** | Tampilan adaptif untuk layar ponsel ($\ge 360$ px) dan desktop; kontras warna legenda dan teks memenuhi standar keterbacaan (WCAG AA $\ge 4{,}5:1$) |
| **Keandalan & Biaya Operasional** | *Uptime* mengikuti SLA Vercel Static Hosting tanpa ketergantungan server *database* berbayar (**biaya Rp0/bulan**) |
| **Etika & Transparansi Data** | Setiap kartu hasil wajib mencantumkan *disclaimer* bahwa hasil bersifat **indikatif pada skala kecamatan/desa** dan bukan pengganti persetujuan KKPR resmi pemerintah daerah |

---

## 8. Standar Kualitas Penelitian untuk Publikasi Minimal SINTA 4 / SINTA 5

Berdasarkan pembaruan tata kelola akreditasi jurnal nasional (**Permendiktisaintek RI No. 9 Tahun 2026**, yang menetapkan peringkat baru **SINTA 1–4** melalui portal ARJUNA, sementara akreditasi SINTA 5–6 eksisting tetap berlaku hingga masa akreditasinya berakhir), **menargetkan standar SINTA 4** merupakan batas aman terbaik agar naskah skripsi siap terbit baik di jurnal PWK/Geomatika/Sistem Informasi SINTA 4 maupun SINTA 5 eksisting.

Dalam instrumen ARJUNA, **Substansi Artikel** memegang bobot penilaian terbesar (39 dari 100 poin). Berikut matriks pemenuhan standar yang harus melekat sejak tahap perancangan hingga penulisan artikel:

| Aspek Penilaian ARJUNA / SINTA 4–5 | Syarat Standar Publikasi | Penerapan Spesifik pada Proyek Si-Lolak |
| :--- | :--- | :--- |
| **1. Struktur & Bahasa Ilmiah** | Format IMRAD (*Introduction, Method, Results and Discussion, Conclusion*), judul spesifik ($\le 15$ kata), abstrak terstruktur (Indonesia & Inggris) memuat angka hasil utama | Naskah menyatukan temuan spasial Kecamatan Lolak dan evaluasi arsitektur WebGIS dalam satu alur IMRAD yang runtut |
| **2. State-of-the-Art & Research Gap** | Pendahuluan memetakan studi terdahulu dan menegaskan celah ilmiah secara eksplisit | Memposisikan studi secara tajam terhadap Pilomonu et al. (2021) dan Lauma et al. (2021), plus membandingkan *desktop GIS* konvensional vs *Cloud-GIS + Rust WASM WebGIS* |
| **3. Kemutakhiran & Kualitas Pustaka** | Minimal **15 rujukan** (ideal 25–35); **>80% sumber acuan primer** (jurnal/prosiding) dan **>80% terbitan $\le 10$ tahun terakhir** (2016–2026) | Proposal sudah memiliki **33 rujukan APA 7**; saat menulis artikel jurnal, pastikan minimal 20–25 rujukan merupakan artikel jurnal bereputasi 2016–2026 (PWK, GIS, WebGIS, WebAssembly) |
| **4. Reproducibility Metodologi** | Langkah, parameter, bobot, rumus, dan perangkat lunak ditulis rinci sehingga peneliti lain dapat mengulanginya | Seluruh bobot 8 parameter SKL (100%), rumus NNA + Uji $Z$, proyeksi UTM 51N, serta tautan repositori GitHub (skrip GEE, notebook Colab, kode Rust WASM) dicantumkan terbuka |
| **5. Validasi Ganda (Kunci Lolos Reviewer)** | Tidak cukup hanya menampilkan *screenshot* peta/aplikasi; wajib ada **pengujian kuantitatif terukur** | **Validasi Spasial:** *Ground check* $\ge 50$ titik/kelas dengan *Confusion Matrix* (target OA $\ge 85\%$ & Kappa $\ge 0{,}80$). **Validasi Sistem:** *Black-Box Testing* (100% lulus), *Benchmark* kecepatan Rust WASM vs JS, dan *Usability Testing* (SUS $\ge 68$) |
| **6. Kedalaman Pembahasan (*Discussion*)** | Mengaitkan temuan dengan teori/studi lain dan regulasi nyata, bukan sekadar membaca tabel | Membahas mengapa desa tertentu memiliki pola mengelompok/linear di zona kendali ketat, mengaitkannya dengan ketiadaan Perda RP3KP & batas RDTR 12 desa, serta mengevaluasi kendala implementasi WebGIS di tingkat desa |
| **7. Etika Publikasi & Transparansi AI** | Bebas plagiarisme (Turnitin < 15–20%), bebas sitasi fiktif (*hallucinated citation*), dan mematuhi kebijakan pengungkapan penggunaan alat bantu AI sesuai pedoman jurnal 2026 | Cek Turnitin sebelum *submit*, verifikasi setiap DOI/referensi secara manual, dan cantumkan pernyataan kontribusi penulis serta deklarasi etika sesuai *author guidelines* jurnal target |

### 8.1 Rekomendasi Rumpun Jurnal Target (Cek Status Aktif di `sinta.kemdiktisaintek.go.id`)

Saat naskah siap dikirim, pilih jurnal sesuai sudut pandang utama naskah (selalu verifikasi peringkat dan masa berlaku akreditasi langsung di portal resmi SINTA sebelum *submit*):

* **Rumpun Perencanaan Wilayah & Kota / Tata Ruang (fokus utama PWK + WebGIS sebagai luaran):** jurnal nasional PWK/perencanaan wilayah terakreditasi SINTA 3–4 (misalnya jurnal prodi PWK perguruan tinggi negeri/swasta atau jurnal tata ruang nasional).
* **Rumpun Geomatika / Penginderaan Jauh / Sistem Informasi Geografis (fokus kuat di GEE + Rust WASM WebGIS):** jurnal geomatika, geografi, atau teknik informatika/sistem informasi terakreditasi SINTA 3–4.

---

## 9. Rencana Pengujian & Validasi (Siap Masuk Bab IV & Naskah Jurnal)

Agar hasil pengujian langsung dapat disajikan sebagai tabel dan grafik ilmiah di Bab IV maupun artikel SINTA 4–5, jalankan empat protokol berikut:

1. **Validasi Akurasi Spasial (*Ground Check*):**
   * Pengambilan sampel *stratified random sampling* minimal **50 titik per kelas** di Kecamatan Lolak menggunakan GPS ponsel / survei lapangan.
   * Hitung *Overall Accuracy* (target $\ge 85\%$), *User's Accuracy*, *Producer's Accuracy*, dan *Koefisien Kappa* di Google Colab.
2. **Pengujian Fungsional (*Black-Box Testing*):**
   * Menguji seluruh skenario FR-01 hingga FR-08 pada minimal 2 perangkat (laptop dan ponsel Android/iOS) dan 2 browser (Chrome & Safari/Firefox) dengan target **100% skenario valid**.
3. **Pengujian Kinerja Komputasi (*Benchmark* Rust WASM vs. JavaScript):**
   * Menjalankan simulasi 100, 1.000, dan 5.000 kueri titik acak di Kecamatan Lolak untuk membandingkan waktu eksekusi rata-rata (ms) antara modul **Rust WASM (`geo`)** dan **JavaScript murni (`Turf.js`)**. Hasil tabel perbandingan ini menjadi bukti empiris kuat untuk *novelty* sisi IT di jurnal SINTA 4.
4. **Pengujian Ketergunaan (*System Usability Scale / SUS*):**
   * Membagikan 10 butir kuesioner standar SUS (skala Likert 1–5) kepada **15–30 responden** (perwakilan aparat desa/kecamatan Lolak, mahasiswa/praktisi PWK, dan warga) setelah mencoba fitur *Cek Kelayakan Lokasi Mandiri*.
   * Target skor rata-rata SUS **$\ge 68$** (kategori *Acceptable / Good*, ideal $\ge 75$).

---

## 10. Roadmap Pengerjaan & Kriteria Keberhasilan (*Definition of Done*)

| Fase | Fokus Pekerjaan | Keluaran Terukur |
| :--- | :--- | :--- |
| **Fase 1 (Minggu 1–2): Penyiapan Data & GEE** | Pendaftaran GEE, pengumpulan data lokal (26 desa, RDTR 12 desa, RTRW 14 desa, InaRISK/BIG), dan ekspor layer SKL + Open Buildings ke Google Drive | Seluruh layer dasar Kecamatan Lolak tersimpan rapi di Google Drive (`.geojson` / `.tif`) |
| **Fase 2 (Minggu 3–4): Analitik Colab & Validasi Lapangan** | Menjalankan notebook NNA + Uji $Z$, KLT/KB, *multi-ring buffer*, *overlay* 3 lapis, Matriks Tabel 3.4, serta *ground check* lapangan | `zona_pengendalian_lolak.geojson` (< 5 MB), `ringkasan_26_desa.json`, dan laporan *Confusion Matrix* (OA $\ge 85\%$) |
| **Fase 3 (Minggu 5–6): Pengembangan Hybrid WebGIS + Rust WASM** | Menulis modul `rust-spatial/` (`wasm-pack`), membangun UI Vite/Nuxt + MapLibre/Leaflet, integrasi FR-01 s.d. FR-08, dan *deploy* ke Vercel | Tautan produksi aktif `https://<nama-proyek>.vercel.app` yang berjalan lancar di HP & laptop |
| **Fase 4 (Minggu 7–8): Pengujian Sistem & Penulisan Naskah SINTA 4** | Menjalankan *Black-Box Testing*, *Benchmark* WASM vs JS, survei SUS (15–30 responden), finalisasi Bab IV–V, dan penyusunan artikel IMRAD | Paket lengkap skripsi + draf artikel siap *submit* ke jurnal terakreditasi SINTA 4 (Turnitin < 15–20%, referensi terverifikasi) |

### Kriteria Keberhasilan (*Definition of Done*)

Proyek dinyatakan selesai dan siap disidangkan serta dipublikasikan apabila:

* Seluruh 26 desa di Kecamatan Lolak tercakup utuh pada peta WebGIS tanpa celah geometri (*gap/overlap* antarpoligon) dan terverifikasi OA $\ge 85\%$.
* Aplikasi aktif di Vercel dengan tautan HTTPS publik, ukuran `.geojson` < 5 MB, dan fitur *Cek Kelayakan Lokasi Mandiri* merespons < 10 ms melalui modul Rust WASM.
* Hasil 4 protokol pengujian (Akurasi Spasial, Black-Box, Benchmark WASM vs JS, dan SUS $\ge 68$) terdokumentasi lengkap dalam tabel dan grafik untuk Bab IV serta naskah jurnal SINTA 4–5.
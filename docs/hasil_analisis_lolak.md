# Hasil Analisis Spasial Kecamatan Lolak (Data Open-Source Riil)

Dihasilkan langsung secara lokal oleh `scripts/run_spatial_analysis_local.py` tanpa Google Colab.

## 1. Sumber Data
- **Batas 26 desa:** Kemendagri (`71.01.12`) via `cahyadsn/wilayah_boundaries`.
- **Elevasi & Kelerengan:** AWS Open Data Terrarium DEM zoom 12 (`~38.2 m/px`).
- **Bangunan, Jalan, Sungai:** OpenStreetMap Overpass API (`7506` bangunan di dalam batas 26 desa, `76` ruas jalan utama, `43` ruas sungai/aliran air).
- **Curah Hujan (2015–2024):** Open-Meteo ERA5 Historical Archive (5 titik sampel pesisir–perbukitan).

## 2. Rekapitulasi Zona Pengendalian Kecamatan Lolak
- **Total Luas:** `47,013.8 ha`
- **Dapat Dilanjutkan (Zona yang Didorong):** `10,380.2 ha` (`22.1%`)
- **Dibatasi (Zona Kendali Sedang):** `5,710.5 ha` (`12.1%`)
- **Dikendalikan Ketat (Zona Kendali Ketat):** `30,922.9 ha` (`65.8%`)
- **Total Poligon Zona WebGIS:** `372` poligon topografi halus.

## 3. Orientasi Bangunan — Multi-Ring Buffer
| Kelas Jarak | % Bangunan ke Jalan OSM | % Bangunan ke Sungai OSM |
| :--- | ---: | ---: |
| 0-100 m | 98.56% | 2.90% |
| 100-250 m | 1.07% | 8.31% |
| 250-500 m | 0.21% | 17.32% |
| >500 m | 0.16% | 71.46% |

## 4. Ringkasan 26 Desa
| Desa | Basis | Luas (ha) | Bgn OSM | Lereng Rata (%) | >40% (%) | Hujan (mm/th) | NNA (T) | Uji Z | Pola | Z1 / Z2 / Z3 (%) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Baturapa | RTRW | 3194.4 | 0 | 45.9 | 60.6 | 3126 | 0.000 | 0.00 | Sampel | 8.5/9.6/81.9 |
| Baturapa II | RTRW | 3935.7 | 0 | 46.7 | 63.8 | 3015 | 0.000 | 0.00 | Sampel | 6.4/8.0/85.6 |
| Bumbung | RTRW | 357.1 | 200 | 25.5 | 29.1 | 2913 | 0.180 | -22.18 | Mengelompok | 32.5/8.6/58.9 |
| Buntalo | RTRW | 598.4 | 279 | 21.8 | 26.5 | 2940 | 0.244 | -24.16 | Mengelompok | 34.2/11.7/54.1 |
| Buntalo Selatan | RTRW | 752.0 | 234 | 27.4 | 32.7 | 2919 | 0.187 | -23.80 | Mengelompok | 35.6/8.7/55.7 |
| Buntalo Timur | RTRW | 10008.4 | 0 | 36.4 | 38.2 | 2798 | 0.000 | 0.00 | Sampel | 11.2/21.4/67.4 |
| Diat | RTRW | 1312.5 | 279 | 25.4 | 26.5 | 3060 | 0.101 | -28.74 | Mengelompok | 34.0/14.7/51.3 |
| Dulangon | RDTR | 388.7 | 199 | 10.4 | 4.4 | 2966 | 0.263 | -19.89 | Mengelompok | 66.7/8.6/24.7 |
| Labuan Uki | RDTR | 756.7 | 18 | 15.4 | 14.6 | 2925 | 0.905 | -0.77 | Acak | 64.3/10.0/25.7 |
| Lalow | RDTR | 948.2 | 691 | 6.9 | 2.9 | 2976 | 0.378 | -31.27 | Mengelompok | 89.9/4.1/6.0 |
| Lolak | RDTR | 1287.1 | 1203 | 14.2 | 12.6 | 2972 | 0.294 | -46.83 | Mengelompok | 63.5/6.6/29.9 |
| Lolak II | RDTR | 1590.6 | 199 | 26.1 | 25.3 | 3037 | 0.113 | -23.94 | Mengelompok | 30.6/14.0/55.4 |
| Lolak Tombolango | RDTR | 242.9 | 597 | 5.2 | 0.0 | 2970 | 0.402 | -27.93 | Mengelompok | 80.0/3.8/16.2 |
| Mongkoinit | RDTR | 346.2 | 764 | 14.2 | 6.9 | 2962 | 0.347 | -34.51 | Mengelompok | 64.0/16.8/19.2 |
| Mongkoinit Barat | RDTR | 531.3 | 288 | 4.8 | 0.0 | 2948 | 0.304 | -22.59 | Mengelompok | 92.4/4.0/3.6 |
| Motabang | RDTR | 263.3 | 1056 | 5.8 | 0.2 | 2960 | 0.476 | -32.57 | Mengelompok | 97.1/1.6/1.3 |
| Padang Lalow | RDTR | 281.2 | 121 | 20.1 | 17.9 | 2968 | 0.280 | -15.15 | Mengelompok | 49.6/14.3/36.1 |
| Pindol | RTRW | 5763.0 | 150 | 46.5 | 63.2 | 3313 | 0.061 | -21.99 | Mengelompok | 3.9/8.8/87.3 |
| Pindolili | RTRW | 1809.8 | 105 | 41.6 | 54.9 | 3058 | 0.092 | -17.79 | Mengelompok | 12.1/10.4/77.5 |
| Pinogaluman | RDTR | 408.6 | 14 | 16.4 | 11.4 | 2958 | 0.074 | -6.63 | Mengelompok | 55.9/14.3/29.8 |
| Pinogaluman Timur | RDTR | 277.8 | 0 | 27.2 | 30.7 | 2986 | 0.000 | 0.00 | Sampel | 35.0/10.9/54.1 |
| Sauk | RTRW | 4396.9 | 0 | 42.4 | 53.3 | 2926 | 0.000 | 0.00 | Sampel | 6.3/12.7/81.0 |
| Solog | RTRW | 1298.5 | 422 | 11.3 | 8.8 | 2988 | 0.157 | -33.12 | Mengelompok | 65.6/10.4/24.0 |
| Tandu | RTRW | 1016.0 | 306 | 21.5 | 21.7 | 2997 | 0.129 | -29.14 | Mengelompok | 48.6/11.4/40.0 |
| Totabuan | RTRW | 3719.0 | 9 | 46.3 | 65.5 | 3252 | 0.022 | -5.61 | Mengelompok | 8.2/6.4/85.4 |
| Tuyat | RTRW | 1529.5 | 372 | 20.2 | 21.3 | 2989 | 0.149 | -31.41 | Mengelompok | 52.3/11.0/36.7 |

## 5. Keterbatasan yang Wajib Dicantumkan di Naskah
- Parameter **rawan bencana lokal (BPBD/InaRISK)**, **geologi/fondasi (ESDM)**, dan **jenis tanah (BBSDLP)** belum tersedia melalui API terbuka, sehingga digunakan proksi fisik berbasis DEM dan hidrologi.
- Jumlah bangunan berasal dari **OpenStreetMap** (bukan Google Open Buildings v3); beberapa dusun terpencil mungkin belum terpetakan penuh di OSM.
- Nilai **KLT (%)** dihitung indikatif dengan asumsi tapak rata-rata `110 m²/bangunan`.
- Validasi akurasi lapangan (**Confusion Matrix, OA >= 85%, Kappa >= 0,80**) dan uji ketergunaan (**SUS >= 68**) tetap harus dilaksanakan langsung.

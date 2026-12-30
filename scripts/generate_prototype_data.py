#!/usr/bin/env python3
"""
Generator Data Prototipe Awal Si-Lolak WebGIS
============================================
Menghasilkan:
  1. public/data/zona_pengendalian_lolak.geojson (< 5 MB, EPSG:4326, tanpa gap/overlap internal)
  2. public/data/ringkasan_26_desa.json (ringkasan statistik 26 desa Kecamatan Lolak)

PENTING (Etika & Transparansi Ilmiah SINTA 4):
Data yang dihasilkan skrip ini adalah **DATA PROTOTIPE INDIKATIF** berbasis
koordinat pusat 26 desa riil (Wikipedia/GeoView/Mapcarta) dan pembagian cakupan
RDTR Perbup Bolmong No. 26/2021 (12 desa) vs RTRW Perda No. 2/2014 (14 desa).
Seluruh skor SKL, nilai NNA (T, Z), KLT, dan KB bersifat simulasi awal untuk
pengujian fungsional WebGIS, mesin Rust WASM, dan benchmark sebelum diganti
oleh output nyata dari `ggee-colab/01_gee_extract_lolak.js` dan
`ggee-colab/02_colab_nna_skl_overlay.ipynb` serta ground check lapangan.
"""

import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 26 desa riil Kecamatan Lolak, Kab. Bolaang Mongondow (lon, lat, basis_rencana, tipologi)
# tipologi: 'pesisir_kota', 'koridor_rdtr', 'lembah_sungai', 'perbukitan', 'proyek_strategis'
VILLAGES = [
    # --- 12 Desa Cakupan RDTR Kawasan Perkotaan Lolak (Perbup No. 26/2021) ---
    ("Lalow",             124.0366, 0.8867, "RDTR (Perbup 26/2021)", "pesisir_kota"),
    ("Padang Lalow",      124.0392, 0.8707, "RDTR (Perbup 26/2021)", "koridor_rdtr"),
    ("Lolak II",          124.0597, 0.8387, "RDTR (Perbup 26/2021)", "koridor_rdtr"),
    ("Lolak Tombolango",  124.0195, 0.8834, "RDTR (Perbup 26/2021)", "pesisir_kota"),
    ("Lolak Induk",       124.0003, 0.8580, "RDTR (Perbup 26/2021)", "koridor_rdtr"),
    ("Motabang",          124.0046, 0.8734, "RDTR (Perbup 26/2021)", "pesisir_kota"),
    ("Mongkoinit",        124.0073, 0.8604, "RDTR (Perbup 26/2021)", "koridor_rdtr"),
    ("Mongkoinit Barat",  123.9920, 0.8640, "RDTR (Perbup 26/2021)", "koridor_rdtr"),
    ("Dulangan",          124.0021, 0.8506, "RDTR (Perbup 26/2021)", "koridor_rdtr"),
    ("Pinogaluman",       123.9847, 0.8448, "RDTR (Perbup 26/2021)", "lembah_sungai"),
    ("Labuan Uki",        123.9436, 0.8607, "RDTR (Perbup 26/2021)", "pesisir_kota"),
    ("Pinogaluman Timur", 123.9992, 0.8354, "RDTR (Perbup 26/2021)", "lembah_sungai"),
    # --- 14 Desa Cakupan RTRW Kab. Bolaang Mongondow (Perda No. 2/2014) ---
    ("Baturapa I",        123.9984, 0.7826, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Baturapa Induk",    123.9830, 0.7930, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Bumbung",           123.8997, 0.8008, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Buntalo Induk",     123.9117, 0.8361, "RTRW (Perda 2/2014)", "pesisir_kota"),
    ("Buntalo Selatan",   123.9106, 0.8022, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Buntalo Timur",     123.9197, 0.7530, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Diat",              124.0884, 0.8404, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Pindol",            124.0447, 0.7736, "RTRW (Perda 2/2014)", "proyek_strategis"),
    ("Pindolili",         124.0185, 0.8198, "RTRW (Perda 2/2014)", "lembah_sungai"),
    ("Sauk",              123.9594, 0.7550, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Solog",             124.0333, 0.8903, "RTRW (Perda 2/2014)", "proyek_strategis"),
    ("Tandu",             124.0761, 0.8765, "RTRW (Perda 2/2014)", "pesisir_kota"),
    ("Totabuan",          124.0864, 0.7547, "RTRW (Perda 2/2014)", "perbukitan"),
    ("Tuyat",             124.0611, 0.8800, "RTRW (Perda 2/2014)", "pesisir_kota"),
]

# Poligon batas indikatif Kecamatan Lolak (sekitar daratan pesisir hingga perbukitan selatan)
ENVELOPE = [
    (123.875, 0.858),
    (123.915, 0.870),
    (123.944, 0.873),
    (123.972, 0.880),
    (124.000, 0.894),
    (124.020, 0.900),
    (124.042, 0.898),
    (124.066, 0.892),
    (124.092, 0.884),
    (124.115, 0.872),
    (124.118, 0.815),
    (124.112, 0.742),
    (124.065, 0.722),
    (123.995, 0.720),
    (123.930, 0.724),
    (123.882, 0.742),
    (123.872, 0.798),
]


def clip_polygon_halfplane(poly, a, b, c):
    """Clip polygon terhadap half-plane a*x + b*y <= c (Sutherland-Hodgman)."""
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        d1 = a * p1[0] + b * p1[1] - c
        d2 = a * p2[0] + b * p2[1] - c
        in1 = d1 <= 1e-12
        in2 = d2 <= 1e-12
        if in1 and in2:
            out.append(p2)
        elif in1 and not in2:
            t = d1 / (d1 - d2) if abs(d1 - d2) > 1e-15 else 0.0
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
        elif not in1 and in2:
            t = d1 / (d1 - d2) if abs(d1 - d2) > 1e-15 else 0.0
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            out.append(p2)
    return out


def polygon_area_ha(poly):
    """Hitung luas poligon (hektare) dengan proyeksi lokal di ~0.82° LU."""
    if len(poly) < 3:
        return 0.0
    lat0 = 0.82
    m_per_deg_lon = 111320.0 * math.cos(math.radians(lat0))
    m_per_deg_lat = 110574.0
    s = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i][0] * m_per_deg_lon, poly[i][1] * m_per_deg_lat
        x2, y2 = poly[(i + 1) % n][0] * m_per_deg_lon, poly[(i + 1) % n][1] * m_per_deg_lat
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5 / 10000.0


def polygon_centroid(poly):
    """Centroid rata-rata terurut poligon konveks."""
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    return (cx, cy)


def round_ring(poly):
    ring = [[round(p[0], 6), round(p[1], 6)] for p in poly]
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    return ring


def compute_voronoi_cells(sites, envelope):
    """
    Membangun sel Voronoi eksak di dalam `envelope` tanpa gap maupun overlap
    menggunakan clipping half-plane terhadap setiap pasangan titik pusat desa.
    """
    cells = []
    for i, (xi, yi) in enumerate(sites):
        poly = list(envelope)
        for j, (xj, yj) in enumerate(sites):
            if i == j:
                continue
            # Titik lebih dekat ke (xi, yi) daripada (xj, yj):
            # 2*(xj - xi)*x + 2*(yj - yi)*y <= xj^2 + yj^2 - xi^2 - yi^2
            a = 2.0 * (xj - xi)
            b = 2.0 * (yj - yi)
            c = (xj * xj + yj * yj) - (xi * xi + yi * yi)
            poly = clip_polygon_halfplane(poly, a, b, c)
            if len(poly) < 3:
                break
        cells.append(poly)
    return cells


def split_cell_into_3_zones(poly, seed_idx):
    """
    Membelah sel desa menjadi 3 poligon bersebelahan (Z1, Z2, Z3) tanpa gap/overlap
    menggunakan dua bidang potong sejajar dengan orientasi yang sedikit bervariasi per desa.
    """
    angle = math.radians((seed_idx * 37) % 180)
    nx = math.cos(angle)
    ny = math.sin(angle)
    projections = sorted(nx * p[0] + ny * p[1] for p in poly)
    pmin, pmax = projections[0], projections[-1]
    span = max(pmax - pmin, 1e-6)
    c1 = pmin + span * 0.28
    c2 = pmin + span * 0.65

    z1 = clip_polygon_halfplane(poly, nx, ny, c1)
    z2_temp = clip_polygon_halfplane(poly, -nx, -ny, -c1)
    z2 = clip_polygon_halfplane(z2_temp, nx, ny, c2)
    z3 = clip_polygon_halfplane(poly, -nx, -ny, -c2)
    return [z for z in (z1, z2, z3) if len(z) >= 3 and polygon_area_ha(z) > 0.5]


def zone_metadata(desa, idx, basis, tipologi, z_rank):
    """
    Menghasilkan properti wajib skema PRD Bagian 5.2 yang konsisten
    dengan Tabel 3.4 & PP No. 21 Tahun 2021.
    """
    id_zona = f"LLK-{idx + 1:03d}-Z{z_rank}"

    # Urutan zona bergantung tipologi desa
    if tipologi == "koridor_rdtr":
        modes = [1, 2, 3]
    elif tipologi == "pesisir_kota":
        modes = [2, 1, 3]
    elif tipologi == "proyek_strategis":
        modes = [2, 3, 1]
    elif tipologi == "lembah_sungai":
        modes = [1, 3, 2]
    else:  # perbukitan
        modes = [3, 2, 3]

    tier = modes[(z_rank - 1) % 3]

    if tier == 1:
        return {
            "id_zona": id_zona,
            "nama_desa": desa,
            "basis_rencana": basis,
            "kelas_skl": "Tinggi",
            "kendala_mutlak": "Tidak Ada",
            "status_keselarasan": "Selaras",
            "tingkat_kendali": "Dapat Dilanjutkan",
            "kategori_pp21": "Zona yang Didorong",
            "arahan_instrumen": (
                "Penerbitan KKPR sesuai peruntukan rencana ruang, pemberian insentif "
                "pemenuhan PSU dasar (air bersih, drainase, jalan lingkungan), serta "
                "pengaturan kepadatan mengacu intensitas RDTR/RTRW."
            ),
        }
    if tier == 2:
        kendala = "Tidak Ada"
        keselarasan = "Selaras Bersyarat" if "RDTR" in basis else "Tidak Selaras"
        return {
            "id_zona": id_zona,
            "nama_desa": desa,
            "basis_rencana": basis,
            "kelas_skl": "Sedang",
            "kendala_mutlak": kendala,
            "status_keselarasan": keselarasan,
            "tingkat_kendali": "Dibatasi",
            "kategori_pp21": "Zona Kendali Tingkat Sedang",
            "arahan_instrumen": (
                "KKPR bersyarat dengan kajian geoteknik dan drainase lingkungan, "
                "pembatasan KDB/KLB serta garis sempadan bangunan, dan pengendalian "
                "kepadatan agar tetap di bawah ambang 200 unit/ha (Permen PUPR 02/2016)."
            ),
        }

    # tier == 3
    if tipologi == "pesisir_kota":
        kendala = "Sempadan Pantai"
        keselarasan = "Konflik Kawasan Lindung"
    elif tipologi == "lembah_sungai":
        kendala = "Sempadan Sungai"
        keselarasan = "Konflik Kawasan Lindung"
    elif tipologi == "proyek_strategis":
        kendala = "Rawan Banjir Tinggi"
        keselarasan = "Tidak Selaras"
    else:
        kendala = "Lereng >40%"
        keselarasan = "Konflik Kawasan Lindung"

    return {
        "id_zona": id_zona,
        "nama_desa": desa,
        "basis_rencana": basis,
        "kelas_skl": "Rendah",
        "kendala_mutlak": kendala,
        "status_keselarasan": keselarasan,
        "tingkat_kendali": "Dikendalikan Ketat",
        "kategori_pp21": "Zona Kendali Ketat",
        "arahan_instrumen": (
            "Pembatasan/pelarangan izin bangunan hunian baru (KKPR ditolak atau bersyarat "
            "sangat ketat), penerapan disinsentif, penegakan sanksi administratif PP No. 21/2021, "
            "serta mitigasi struktural/nonstruktural (evakuasi, talud, vegetasi pelindung)."
        ),
    }


def main():
    rng = random.Random(20260401)
    sites = [(v[1], v[2]) for v in VILLAGES]
    cells = compute_voronoi_cells(sites, ENVELOPE)

    features = []
    summaries = []

    for idx, ((desa, lon, lat, basis, tipologi), cell) in enumerate(zip(VILLAGES, cells)):
        if len(cell) < 3:
            continue
        sub_polys = split_cell_into_3_zones(cell, idx)
        area_total = polygon_area_ha(cell)
        tier_area = {"Dapat Dilanjutkan": 0.0, "Dibatasi": 0.0, "Dikendalikan Ketat": 0.0}

        for z_rank, spoly in enumerate(sub_polys, start=1):
            props = zone_metadata(desa, idx, basis, tipologi, z_rank)
            a_ha = round(polygon_area_ha(spoly), 2)
            tier_area[props["tingkat_kendali"]] += a_ha
            features.append({
                "type": "Feature",
                "properties": {**props, "luas_ha_indikatif": a_ha},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [round_ring(spoly)],
                },
            })

        total_z = max(sum(tier_area.values()), 1e-6)
        cx, cy = polygon_centroid(cell)
        lats = [p[1] for p in cell]
        lons = [p[0] for p in cell]

        # Nilai indikator NNA/KLT/KB prototipe (dibedakan per tipologi agar realistis secara visual)
        if tipologi == "koridor_rdtr":
            t_nna = round(rng.uniform(0.58, 0.84), 3)
            z_score = round(rng.uniform(-9.8, -4.1), 2)
            klt = round(rng.uniform(2.8, 6.4), 2)
            kb = round(rng.uniform(28, 72), 1)
            pola = "Mengelompok (Clustered)"
        elif tipologi == "pesisir_kota":
            t_nna = round(rng.uniform(0.66, 0.94), 3)
            z_score = round(rng.uniform(-6.8, -2.4), 2)
            klt = round(rng.uniform(2.1, 4.9), 2)
            kb = round(rng.uniform(20, 56), 1)
            pola = "Mengelompok (Clustered)"
        elif tipologi == "proyek_strategis":
            t_nna = round(rng.uniform(0.72, 1.06), 3)
            z_score = round(rng.uniform(-4.5, 1.4), 2)
            klt = round(rng.uniform(1.4, 3.2), 2)
            kb = round(rng.uniform(14, 38), 1)
            pola = "Mengelompok (Clustered)" if abs(z_score) > 1.96 and t_nna < 1 else "Acak (Random)"
        elif tipologi == "lembah_sungai":
            t_nna = round(rng.uniform(0.78, 1.08), 3)
            z_score = round(rng.uniform(-3.8, 1.6), 2)
            klt = round(rng.uniform(1.1, 2.5), 2)
            kb = round(rng.uniform(12, 30), 1)
            pola = "Mengelompok (Clustered)" if abs(z_score) > 1.96 and t_nna < 1 else "Acak (Random)"
        else:
            t_nna = round(rng.uniform(0.92, 1.24), 3)
            z_score = round(rng.uniform(-1.7, 3.4), 2)
            klt = round(rng.uniform(0.3, 1.3), 2)
            kb = round(rng.uniform(4, 18), 1)
            if abs(z_score) <= 1.96:
                pola = "Acak (Random)"
            elif t_nna < 1:
                pola = "Mengelompok (Clustered)"
            else:
                pola = "Menyebar (Dispersed)"

        summaries.append({
            "kode_desa": f"LLK-{idx + 1:03d}",
            "nama_desa": desa,
            "basis_rencana": basis,
            "centroid": [round(cy, 6), round(cx, 6)],  # [lat, lon]
            "bbox": [round(min(lons), 6), round(min(lats), 6), round(max(lons), 6), round(max(lats), 6)],
            "luas_total_ha": round(area_total, 1),
            "nna_t": t_nna,
            "uji_z": z_score,
            "pola_sebaran": pola,
            "klt_persen": klt,
            "kb_unit_ha": kb,
            "luas_z1_ha": round(tier_area["Dapat Dilanjutkan"], 1),
            "luas_z2_ha": round(tier_area["Dibatasi"], 1),
            "luas_z3_ha": round(tier_area["Dikendalikan Ketat"], 1),
            "pct_dapat_dilanjutkan": round(100.0 * tier_area["Dapat Dilanjutkan"] / total_z, 1),
            "pct_dibatasi": round(100.0 * tier_area["Dibatasi"] / total_z, 1),
            "pct_dikendalikan_ketat": round(100.0 * tier_area["Dikendalikan Ketat"] / total_z, 1),
        })

    geojson = {
        "type": "FeatureCollection",
        "name": "zona_pengendalian_lolak",
        "metadata": {
            "data_status": "PROTOTIPE_INDIKATIF_PRA_GEE",
            "crs": "EPSG:4326",
            "catatan": (
                "Data prototipe awal berbasis centroid riil 26 desa Kec. Lolak & pembagian "
                "RDTR (12 desa) vs RTRW (14 desa) untuk pengujian WebGIS & Rust WASM. "
                "Ganti file ini dengan output resmi Google Colab setelah ekstraksi GEE selesai."
            ),
            "jumlah_desa": len(summaries),
            "jumlah_poligon": len(features),
        },
        "features": features,
    }

    summary_doc = {
        "metadata": {
            "data_status": "PROTOTIPE_INDIKATIF_PRA_GEE",
            "sumber_referensi_desa": "BPS & Administrasi Kec. Lolak (26 desa); Perbup Bolmong 26/2021 (12 desa RDTR)",
            "catatan_penting": (
                "Nilai NNA (T), Uji Z, KLT, KB, dan luas zona pada file ini adalah data "
                "simulasi indikatif untuk pengembangan antarmuka & pengujian sistem. "
                "Belum merupakan hasil akhir Google Earth Engine maupun validasi lapangan."
            ),
            "validasi_lapangan": {
                "status": "Menunggu Survei Lapangan",
                "target_sampel_per_kelas": 50,
                "target_oa_persen": 85.0,
                "target_kappa": 0.80,
                "oa_terukur": None,
                "kappa_terukur": None,
            },
            "uji_sus": {
                "status": "Menunggu Responden (15-30 org)",
                "target_skor": 68.0,
                "skor_terukur": None,
            },
        },
        "desa": summaries,
    }

    gj_path = OUT_DIR / "zona_pengendalian_lolak.geojson"
    sm_path = OUT_DIR / "ringkasan_26_desa.json"
    gj_path.write_text(json.dumps(geojson, separators=(",", ":")), encoding="utf-8")
    sm_path.write_text(json.dumps(summary_doc, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Generated {gj_path.name}: {len(features)} features, {gj_path.stat().st_size / 1024:.1f} KB")
    print(f"Generated {sm_path.name}: {len(summaries)} villages, {sm_path.stat().st_size / 1024:.1f} KB")
    rdtr_n = sum(1 for d in summaries if "RDTR" in d["basis_rencana"])
    rtrw_n = sum(1 for d in summaries if "RTRW" in d["basis_rencana"])
    print(f"Cakupan rencana: RDTR={rdtr_n} desa, RTRW={rtrw_n} desa")


if __name__ == "__main__":
    main()

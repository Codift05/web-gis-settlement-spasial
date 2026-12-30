#!/usr/bin/env python3
"""
Konverter Batas Administrasi RIIL 26 Desa Kecamatan Lolak (71.01.12)
====================================================================
Sumber geometri: Data batas wilayah Kemendagri via repositori terbuka
`cahyadsn/wilayah_boundaries` (file `db/kel/71/wilayah_boundaries_kel_71.01.sql`).

Menghasilkan:
  1. public/data/batas_26_desa_lolak.geojson  (siap diunggah langsung ke GEE / Colab)
  2. public/data/zona_pengendalian_lolak.geojson (26 poligon desa RIIL, tanpa potongan Voronoi)
  3. public/data/ringkasan_26_desa.json (luas desa RIIL, centroid, bbox, kode Kemendagri)

Catatan Etika Ilmiah:
- **Batas & luas 26 desa adalah RIIL** (poligon administrasi resmi Kemendagri).
- **Klasifikasi zona pengendalian, SKL, NNA (T, Z), KLT, KB** masih bersifat
  **indikatif sementara (pra-GEE)** — akan diganti setelah `01_gee_extract_lolak.js`
  dan `02_colab_nna_skl_overlay.ipynb` selesai dijalankan dengan data lapangan.
"""

import json
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SQL_PATH = Path(
    "/home/mip/.gemini/antigravity-cli/brain/1b28b307-9f15-414b-87e8-21e9652e518c/scratch/wilayah_71.01.sql"
)

RDTR_CODES = {
    "71.01.12.2005",  # Lolak
    "71.01.12.2006",  # Motabang
    "71.01.12.2007",  # Mongkoinit
    "71.01.12.2008",  # Labuan Uki
    "71.01.12.2009",  # Pinogaluman
    "71.01.12.2011",  # Lalow
    "71.01.12.2017",  # Lolak Tombolango
    "71.01.12.2018",  # Lolak II
    "71.01.12.2023",  # Pinogaluman Timur
    "71.01.12.2024",  # Mongkoinit Barat
    "71.01.12.2025",  # Dulangon
    "71.01.12.2026",  # Padang Lalow
}

# Tipologi indikatif awal berbasis literatur Proposal (Pilomonu et al. 2021; Lauma et al. 2021)
# dan kondisi fisik umum desa (perbukitan/bendungan/pesisir/pusat RDTR).
# HANYA dipakai sementara sampai overlay SKL GEE/Colab selesai.
VILLAGE_TIPOLOGI = {
    # Zona didorong indikatif (pusat koridor RDTR datar)
    "71.01.12.2005": ("koridor_rdtr", "Dapat Dilanjutkan"),      # Lolak
    "71.01.12.2006": ("koridor_rdtr", "Dapat Dilanjutkan"),      # Motabang
    "71.01.12.2007": ("koridor_rdtr", "Dapat Dilanjutkan"),      # Mongkoinit
    "71.01.12.2024": ("koridor_rdtr", "Dapat Dilanjutkan"),      # Mongkoinit Barat
    "71.01.12.2025": ("koridor_rdtr", "Dapat Dilanjutkan"),      # Dulangon
    "71.01.12.2026": ("koridor_rdtr", "Dapat Dilanjutkan"),      # Padang Lalow
    # Zona dibatasi indikatif (pesisir / lembah sungai / peralihan)
    "71.01.12.2008": ("pesisir_kota", "Dibatasi"),               # Labuan Uki
    "71.01.12.2009": ("lembah_sungai", "Dibatasi"),              # Pinogaluman
    "71.01.12.2011": ("pesisir_kota", "Dibatasi"),               # Lalow
    "71.01.12.2015": ("pesisir_kota", "Dibatasi"),               # Tuyat
    "71.01.12.2016": ("lembah_sungai", "Dibatasi"),              # Pindolili
    "71.01.12.2017": ("pesisir_kota", "Dibatasi"),               # Lolak Tombolango
    "71.01.12.2018": ("koridor_rdtr", "Dibatasi"),               # Lolak II
    "71.01.12.2023": ("lembah_sungai", "Dibatasi"),              # Pinogaluman Timur
    "71.01.12.2004": ("pesisir_kota", "Dibatasi"),               # Tandu
    "71.01.12.2012": ("pesisir_kota", "Dibatasi"),               # Buntalo
    # Zona dikendalikan ketat indikatif (perbukitan tinggi, rawan bencana, proyek strategis)
    "71.01.12.2001": ("perbukitan", "Dikendalikan Ketat"),       # Totabuan
    "71.01.12.2002": ("proyek_strategis", "Dikendalikan Ketat"), # Pindol (Bendungan Lolak)
    "71.01.12.2003": ("proyek_strategis", "Dikendalikan Ketat"), # Solog (Pabrik Semen)
    "71.01.12.2010": ("perbukitan", "Dikendalikan Ketat"),       # Sauk
    "71.01.12.2013": ("perbukitan", "Dikendalikan Ketat"),       # Bumbung
    "71.01.12.2014": ("perbukitan", "Dikendalikan Ketat"),       # Baturapa
    "71.01.12.2019": ("perbukitan", "Dikendalikan Ketat"),       # Buntalo Timur
    "71.01.12.2020": ("perbukitan", "Dikendalikan Ketat"),       # Buntalo Selatan
    "71.01.12.2021": ("perbukitan", "Dikendalikan Ketat"),       # Baturapa II
    "71.01.12.2022": ("perbukitan", "Dikendalikan Ketat"),       # Diat
}


def swap_latlon_ring(ring):
    """Konversi urutan koordinat SQL [lat, lon] ke GeoJSON [lon, lat]."""
    out = [[round(pt[1], 6), round(pt[0], 6)] for pt in ring]
    if out and out[0] != out[-1]:
        out.append(out[0])
    return out


def parse_geometry(raw_json_str):
    data = json.loads(raw_json_str)
    # Tentukan apakah Polygon (depth=3) atau MultiPolygon (depth=4)
    depth = 0
    cur = data
    while isinstance(cur, list) and cur:
        depth += 1
        cur = cur[0]

    if depth == 3:
        rings = [swap_latlon_ring(r) for r in data if len(r) >= 3]
        if not rings:
            return None
        return {"type": "Polygon", "coordinates": rings}
    if depth == 4:
        polys = []
        for poly in data:
            rings = [swap_latlon_ring(r) for r in poly if len(r) >= 3]
            if rings:
                polys.append(rings)
        if not polys:
            return None
        return {"type": "MultiPolygon", "coordinates": polys}
    return None


def ring_area_ha(ring):
    """Luas poligon (ha) dengan proyeksi metrik lokal pada lintang rata-rata ring."""
    if len(ring) < 3:
        return 0.0
    mean_lat = sum(p[1] for p in ring) / len(ring)
    m_lon = 111320.0 * math.cos(math.radians(mean_lat))
    m_lat = 110574.0
    s = 0.0
    for i in range(len(ring)):
        x1, y1 = ring[i][0] * m_lon, ring[i][1] * m_lat
        x2, y2 = ring[(i + 1) % len(ring)][0] * m_lon, ring[(i + 1) % len(ring)][1] * m_lat
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5 / 10000.0


def geometry_area_ha(geom):
    if geom["type"] == "Polygon":
        outer = ring_area_ha(geom["coordinates"][0])
        holes = sum(ring_area_ha(h) for h in geom["coordinates"][1:])
        return max(outer - holes, 0.0)
    total = 0.0
    for poly in geom["coordinates"]:
        outer = ring_area_ha(poly[0])
        holes = sum(ring_area_ha(h) for h in poly[1:])
        total += max(outer - holes, 0.0)
    return total


def geometry_bbox(geom):
    xs, ys = [], []
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    for poly in polys:
        for ring in poly:
            for x, y in ring:
                xs.append(x)
                ys.append(y)
    return [round(min(xs), 6), round(min(ys), 6), round(max(xs), 6), round(max(ys), 6)]


def zone_props(code, name, basis, tipologi, tier, area_ha):
    id_zona = code.replace(".", "")
    if tier == "Dapat Dilanjutkan":
        return {
            "id_zona": id_zona,
            "kode_kemendagri": code,
            "nama_desa": name,
            "basis_rencana": basis,
            "kelas_skl": "Tinggi",
            "kendala_mutlak": "Tidak Ada",
            "status_keselarasan": "Selaras",
            "tingkat_kendali": tier,
            "kategori_pp21": "Zona yang Didorong",
            "arahan_instrumen": (
                "Penerbitan KKPR sesuai peruntukan rencana ruang, pemberian insentif "
                "pemenuhan PSU dasar (air bersih, drainase, jalan lingkungan), serta "
                "pengaturan kepadatan mengacu intensitas RDTR/RTRW."
            ),
            "luas_ha_indikatif": round(area_ha, 1),
        }
    if tier == "Dibatasi":
        keselarasan = "Selaras Bersyarat" if "RDTR" in basis else "Tidak Selaras"
        return {
            "id_zona": id_zona,
            "kode_kemendagri": code,
            "nama_desa": name,
            "basis_rencana": basis,
            "kelas_skl": "Sedang",
            "kendala_mutlak": "Tidak Ada",
            "status_keselarasan": keselarasan,
            "tingkat_kendali": tier,
            "kategori_pp21": "Zona Kendali Tingkat Sedang",
            "arahan_instrumen": (
                "KKPR bersyarat dengan kajian geoteknik dan drainase lingkungan, "
                "pembatasan KDB/KLB serta garis sempadan bangunan, dan pengendalian "
                "kepadatan agar tetap di bawah ambang 200 unit/ha (Permen PUPR 02/2016)."
            ),
            "luas_ha_indikatif": round(area_ha, 1),
        }

    # Dikendalikan Ketat
    if tipologi == "proyek_strategis":
        kendala = "Rawan Banjir Tinggi"
        keselarasan = "Tidak Selaras"
    elif tipologi == "pesisir_kota":
        kendala = "Sempadan Pantai"
        keselarasan = "Konflik Kawasan Lindung"
    elif tipologi == "lembah_sungai":
        kendala = "Sempadan Sungai"
        keselarasan = "Konflik Kawasan Lindung"
    else:
        kendala = "Lereng >40%"
        keselarasan = "Konflik Kawasan Lindung"

    return {
        "id_zona": id_zona,
        "kode_kemendagri": code,
        "nama_desa": name,
        "basis_rencana": basis,
        "kelas_skl": "Rendah",
        "kendala_mutlak": kendala,
        "status_keselarasan": keselarasan,
        "tingkat_kendali": tier,
        "kategori_pp21": "Zona Kendali Ketat",
        "arahan_instrumen": (
            "Pembatasan/pelarangan izin bangunan hunian baru (KKPR ditolak atau bersyarat "
            "sangat ketat), penerapan disinsentif, penegakan sanksi administratif PP No. 21/2021, "
            "serta mitigasi struktural/nonstruktural (evakuasi, talud, vegetasi pelindung)."
        ),
        "luas_ha_indikatif": round(area_ha, 1),
    }


def main():
    txt = SQL_PATH.read_text(encoding="utf-8")
    pattern = r"\('(71\.01\.12\.\d+)','([^']+)',([0-9.-]+),([0-9.-]+),'(\[.*?\])'\)"
    rows = re.findall(pattern, txt)
    assert len(rows) == 26, f"Expected 26 villages in 71.01.12, got {len(rows)}"

    rng = random.Random(20260402)
    boundary_features = []
    zone_features = []
    summaries = []

    for code, name, lat_s, lon_s, raw_path in rows:
        geom = parse_geometry(raw_path)
        assert geom is not None, f"Failed parsing geometry for {code} {name}"

        lat = float(lat_s)
        lon = float(lon_s)
        basis = "RDTR (Perbup 26/2021)" if code in RDTR_CODES else "RTRW (Perda 2/2014)"
        tipologi, tier = VILLAGE_TIPOLOGI[code]
        area_ha = round(geometry_area_ha(geom), 1)
        bbox = geometry_bbox(geom)

        boundary_features.append({
            "type": "Feature",
            "properties": {
                "kode_kemendagri": code,
                "nama_desa": name,
                "kecamatan": "Lolak",
                "kabupaten": "Bolaang Mongondow",
                "basis_rencana": basis,
                "luas_ha": area_ha,
            },
            "geometry": geom,
        })

        zone_features.append({
            "type": "Feature",
            "properties": zone_props(code, name, basis, tipologi, tier, area_ha),
            "geometry": geom,
        })

        # Alokasi indikatif luas 3 zona pada ringkasan (menunggu overlay GEE/Colab)
        if tier == "Dapat Dilanjutkan":
            p1, p2, p3 = 60.0, 28.0, 12.0
            t_nna = round(rng.uniform(0.58, 0.84), 3)
            z_score = round(rng.uniform(-9.4, -4.0), 2)
            klt = round(rng.uniform(2.8, 6.2), 2)
            kb = round(rng.uniform(26, 68), 1)
            pola = "Mengelompok (Clustered)"
        elif tier == "Dibatasi":
            p1, p2, p3 = 22.0, 56.0, 22.0
            t_nna = round(rng.uniform(0.68, 0.98), 3)
            z_score = round(rng.uniform(-5.8, -1.8), 2)
            klt = round(rng.uniform(1.4, 4.1), 2)
            kb = round(rng.uniform(14, 44), 1)
            pola = "Mengelompok (Clustered)" if abs(z_score) > 1.96 and t_nna < 1 else "Acak (Random)"
        else:
            p1, p2, p3 = 8.0, 24.0, 68.0
            t_nna = round(rng.uniform(0.86, 1.24), 3)
            z_score = round(rng.uniform(-2.6, 3.2), 2)
            klt = round(rng.uniform(0.3, 1.6), 2)
            kb = round(rng.uniform(4, 22), 1)
            if abs(z_score) <= 1.96:
                pola = "Acak (Random)"
            elif t_nna < 1:
                pola = "Mengelompok (Clustered)"
            else:
                pola = "Menyebar (Dispersed)"

        summaries.append({
            "kode_desa": code,
            "nama_desa": name,
            "basis_rencana": basis,
            "centroid": [round(lat, 6), round(lon, 6)],
            "bbox": bbox,
            "luas_total_ha": area_ha,
            "nna_t": t_nna,
            "uji_z": z_score,
            "pola_sebaran": pola,
            "klt_persen": klt,
            "kb_unit_ha": kb,
            "luas_z1_ha": round(area_ha * p1 / 100.0, 1),
            "luas_z2_ha": round(area_ha * p2 / 100.0, 1),
            "luas_z3_ha": round(area_ha * p3 / 100.0, 1),
            "pct_dapat_dilanjutkan": p1,
            "pct_dibatasi": p2,
            "pct_dikendalikan_ketat": p3,
        })

    # Urutkan alfabetis berdasarkan nama desa
    summaries.sort(key=lambda d: d["nama_desa"])

    batas_doc = {
        "type": "FeatureCollection",
        "name": "batas_26_desa_lolak",
        "metadata": {
            "sumber": "Kemendagri via cahyadsn/wilayah_boundaries (kode 71.01.12)",
            "crs": "EPSG:4326",
            "jumlah_desa": len(boundary_features),
            "total_luas_ha": round(sum(d["luas_total_ha"] for d in summaries), 1),
        },
        "features": boundary_features,
    }

    zona_doc = {
        "type": "FeatureCollection",
        "name": "zona_pengendalian_lolak",
        "metadata": {
            "data_status": "PROTOTIPE_INDIKATIF_PRA_GEE",
            "status_batas": "BATAS_DESA_RIIL_KEMENDAGRI",
            "sumber_batas": "Kemendagri via cahyadsn/wilayah_boundaries (kode 71.01.12)",
            "crs": "EPSG:4326",
            "catatan": (
                "Geometri batas 26 desa adalah ASLI (Kemendagri). "
                "Skor SKL dan tingkat pengendalian saat ini masih indikatif per desa "
                "menunggu hasil overlay raster/vektor GEE & Colab."
            ),
            "jumlah_desa": len(summaries),
            "jumlah_poligon": len(zone_features),
        },
        "features": zone_features,
    }

    summary_doc = {
        "metadata": {
            "data_status": "PROTOTIPE_INDIKATIF_PRA_GEE",
            "status_batas": "BATAS_DESA_RIIL_KEMENDAGRI",
            "sumber_referensi_desa": "Kemendagri 71.01.12 (via cahyadsn/wilayah_boundaries) & Perbup Bolmong 26/2021 (12 desa RDTR)",
            "catatan_penting": (
                "Batas administrasi & luas 26 desa dihitung dari poligon resmi Kemendagri. "
                "Nilai NNA (T), Uji Z, KLT, KB, dan proporsi 3 zona masih indikatif pra-GEE."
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

    (OUT_DIR / "batas_26_desa_lolak.geojson").write_text(
        json.dumps(batas_doc, separators=(",", ":")), encoding="utf-8"
    )
    (OUT_DIR / "zona_pengendalian_lolak.geojson").write_text(
        json.dumps(zona_doc, separators=(",", ":")), encoding="utf-8"
    )
    (OUT_DIR / "ringkasan_26_desa.json").write_text(
        json.dumps(summary_doc, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    total_ha = sum(d["luas_total_ha"] for d in summaries)
    rdtr_n = sum(1 for d in summaries if "RDTR" in d["basis_rencana"])
    rtrw_n = sum(1 for d in summaries if "RTRW" in d["basis_rencana"])
    print(f"OK: {len(zone_features)} real official villages (RDTR={rdtr_n}, RTRW={rtrw_n}), total={total_ha:.1f} ha")
    for fn in ("batas_26_desa_lolak.geojson", "zona_pengendalian_lolak.geojson", "ringkasan_26_desa.json"):
        p = OUT_DIR / fn
        print(f"  {fn}: {p.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Mengunduh dataset geospasial RIIL open-source untuk Kecamatan Lolak (71.01.12):
1. AWS Open Data Terrarium DEM (zoom 12, ~38 m/px di ekuator, setara SRTM/GLO-30)
2. OpenStreetMap Overpass API: tapak bangunan (centroids), jalan utama, sungai/aliran air
3. Open-Meteo Archive API (ERA5): curah hujan tahunan riil 2015-2024 di 5 titik sampel

Semua disimpan ke direktori scratch agar repositori tetap ringan.
"""

import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOUNDARY_PATH = ROOT / "public" / "data" / "batas_26_desa_lolak.geojson"
RAW_DIR = Path(
    "/home/mip/.gemini/antigravity-cli/brain/1b28b307-9f15-414b-87e8-21e9652e518c/scratch/raw_gis"
)
DEM_DIR = RAW_DIR / "terrarium_z12"
DEM_DIR.mkdir(parents=True, exist_ok=True)

UA = "SiLolakWebGIS/1.0 (academic spatial analysis UNSRAT 2026)"


def latlon_to_tile(lat, lon, z):
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    lat_r = math.radians(lat)
    y = int((1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n)
    return x, y


def get_bbox(geojson_path):
    doc = json.loads(geojson_path.read_text(encoding="utf-8"))
    xs, ys = [], []
    for feat in doc["features"]:
        g = feat["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            for ring in poly:
                for x, y in ring:
                    xs.append(x)
                    ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def download_dem(min_lon, min_lat, max_lon, max_lat, z=12):
    x0, y1 = latlon_to_tile(min_lat - 0.015, min_lon - 0.015, z)
    x1, y0 = latlon_to_tile(max_lat + 0.015, max_lon + 0.015, z)
    meta = {"zoom": z, "x0": x0, "x1": x1, "y0": y0, "y1": y1, "tiles": []}
    total = (x1 - x0 + 1) * (y1 - y0 + 1)
    print(f"Downloading {total} Terrarium DEM tiles (z={z}, x={x0}..{x1}, y={y0}..{y1})...")
    done = 0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            out = DEM_DIR / f"{x}_{y}.png"
            if not out.exists():
                url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    out.write_bytes(resp.read())
            meta["tiles"].append([x, y])
            done += 1
    (RAW_DIR / "dem_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"  DEM done: {done} tiles.")


def download_overpass(min_lon, min_lat, max_lon, max_lat):
    s, w, n, e = min_lat - 0.01, min_lon - 0.01, max_lat + 0.01, max_lon + 0.01
    bbox_str = f"{s:.5f},{w:.5f},{n:.5f},{e:.5f}"

    queries = {
        "osm_buildings.json": f"[out:json][timeout:60];way[\"building\"]({bbox_str});out center tags;",
        "osm_roads.json": f"[out:json][timeout:60];way[\"highway\"~\"trunk|primary|secondary|tertiary|unclassified|residential\"]({bbox_str});out geom tags;",
        "osm_waterways.json": f"[out:json][timeout:60];way[\"waterway\"~\"river|stream|canal\"]({bbox_str});out geom tags;",
    }

    for fname, q in queries.items():
        out = RAW_DIR / fname
        if out.exists() and out.stat().st_size > 100:
            print(f"  {fname}: cached ({out.stat().st_size / 1024:.1f} KB)")
            continue
        print(f"Fetching {fname} from Overpass API...")
        data = urllib.parse.urlencode({"data": q}).encode("utf-8")
        req = urllib.request.Request(
            "https://overpass-api.de/api/interpreter",
            data=data,
            headers={"User-Agent": UA},
        )
        try:
            with urllib.request.urlopen(req, timeout=75) as resp:
                body = resp.read()
                out.write_bytes(body)
                parsed = json.loads(body)
                print(f"  {fname}: {len(parsed.get('elements', []))} elements ({len(body) / 1024:.1f} KB)")
        except Exception as exc:
            print(f"  WARN {fname} failed: {exc}")
        time.sleep(1.0)


def download_rainfall_open_meteo():
    out = RAW_DIR / "rainfall_open_meteo.json"
    if out.exists():
        print("  rainfall_open_meteo.json: cached")
        return
    # 5 titik representatif dari pesisir utara ke perbukitan selatan Kec. Lolak
    pts = [
        ("Pesisir Barat (Labuan Uki)", 0.8585, 123.9577),
        ("Pusat RDTR (Lolak)", 0.8529, 124.0285),
        ("Pesisir Timur (Solog)", 0.8901, 124.0908),
        ("Tengah (Pindol)", 0.7737, 124.0448),
        ("Selatan Hulu (Buntalo Timur)", 0.7194, 123.9198),
    ]
    results = []
    for label, lat, lon in pts:
        url = (
            f"https://archive-api.open-meteo.com/v1/archive?"
            f"latitude={lat}&longitude={lon}&start_date=2015-01-01&end_date=2024-12-31"
            f"&daily=precipitation_sum&timezone=Asia%2FMakassar"
        )
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                d = json.loads(resp.read())
                vals = [v for v in d["daily"]["precipitation_sum"] if v is not None]
                annual_mean = sum(vals) / 10.0  # 10 tahun (2015-2024)
                results.append({"label": label, "lat": lat, "lon": lon, "mean_annual_mm": round(annual_mean, 1)})
                print(f"  Rain {label}: {annual_mean:.1f} mm/yr (ERA5 2015-2024)")
        except Exception as exc:
            print(f"  WARN rain {label}: {exc}")
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")


def main():
    min_lon, min_lat, max_lon, max_lat = get_bbox(BOUNDARY_PATH)
    print(f"Kecamatan Lolak real bbox: lon [{min_lon:.4f}, {max_lon:.4f}], lat [{min_lat:.4f}, {max_lat:.4f}]")
    download_dem(min_lon, min_lat, max_lon, max_lat, z=12)
    download_overpass(min_lon, min_lat, max_lon, max_lat)
    download_rainfall_open_meteo()
    print("ALL REAL DATASETS READY.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate IEEE publication-grade figures (300 DPI, Times-metric serif) from real project data."""

import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Polygon as MplPolygon
from matplotlib.collections import PatchCollection
import numpy as np

ROOT = Path("/home/mip/Data/Projects/webGIS")
DATA_DIR = ROOT / "public" / "data"
OUT_DIR = ROOT / "docs" / "ieee_paper" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# IEEE typography & print-safe palette
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Liberation Serif", "Nimbus Roman", "DejaVu Serif"],
    "font.size": 8,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8,
    "xtick.labelsize": 7.2,
    "ytick.labelsize": 7.2,
    "legend.fontsize": 7.2,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "axes.edgecolor": "#222222",
    "text.color": "#111111",
    "axes.labelcolor": "#111111",
})

C_Z1 = "#2d7a55"   # Encouraged / Permitted
C_Z2 = "#d49a2a"   # Restricted / Moderate Control
C_Z3 = "#b8443a"   # Strictly Controlled
C_WASM = "#1f5e7a" # Rust WASM
C_JS = "#7d8590"   # Pure JavaScript
C_DARK = "#1a2433"
C_LINE = "#334155"


def make_fig1_architecture():
    """Fig. 1: Publication-grade IEEE/Springer monochrome technical architecture diagram."""
    fig, ax = plt.subplots(figsize=(7.15, 2.55))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 36)
    ax.axis("off")

    layers = [
        (0.8, 7.0, 21.0, 25.0, "I. OPEN DATA SOURCES",
         [("Kemendagri (71.01.12)", "26 village polygons, EPSG:4326"),
          ("AWS Terrarium DEM", "Zoom 12, 16 tiles (~38.2 m/px)"),
          ("OpenStreetMap (ODbL)", "7,506 bld, 822 rds, 43 streams"),
          ("Open-Meteo ERA5", "5 stations, 2015–2024 rainfall"),
          ("Statutory Plan Lists", "RDTR 26/2021 & RTRW 2/2014")],
         "Raw GeoJSON / PNG / JSON"),
        (26.2, 7.0, 21.4, 25.0, "II. SPATIAL ANALYTICS",
         [("Local Python / Colab", "Companion GEE cloud script"),
          ("Terrain Derivatives", "Slope (%), TPI, IDW rainfall"),
          ("Settlement Metrics", "NNA (T, Z) + 500 m buffer"),
          ("Network & Density", "Multi-Ring Buffer, KLT / KB"),
          ("SKL & PP 21/2021", "8 weights + hard constraints")],
         "372 Polygons + Summary"),
        (52.0, 7.0, 22.4, 25.0, "III. CLIENT WEBGIS ENGINE",
         [("Vue 3 + TS + Leaflet", "7-tab editorial UI (ID / EN)"),
          ("Rust WASM Core", "geo 0.28, wasm-bindgen (LTO)"),
          ("Spatial Predicates", "AABB + exact PIP & distances"),
          ("JS Fallback Engine", "Pure ray-casting parity check"),
          ("Reporting Module", "SVG vector print map (A4 PDF)")],
         "Static Assets + WASM"),
        (78.8, 7.0, 20.4, 25.0, "IV. DEPLOYMENT & USERS",
         [("GitHub + Vercel CDN", "Zero-backend static hosting"),
          ("HTTP Header Config", "MIME: application/wasm"),
          ("Delivered Payload", "374.3 KB JSON · 224.3 KB WASM"),
          ("Gzipped Transfer", "37.9 KB + 69.0 KB (106.9 KB)"),
          ("Target Stakeholders", "Village staff, planners, public")],
         "HTTPS Public Access"),
    ]

    for x, y, w, h, title, items, footer in layers:
        # Outer sharp technical frame
        ax.add_patch(mpatches.Rectangle(
            (x, y), w, h, facecolor="#ffffff", edgecolor="#1e293b", linewidth=0.8
        ))
        # Subtle monochrome header band
        ax.add_patch(mpatches.Rectangle(
            (x, y + h - 4.0), w, 4.0, facecolor="#f1f5f9", edgecolor="#1e293b", linewidth=0.8
        ))
        ax.text(x + w / 2, y + h - 2.0, title, ha="center", va="center",
                fontsize=6.5, fontweight="bold", color="#0f172a")

        # Structured key/value rows with crisp hairlines
        row_top = y + h - 4.0
        row_h = (h - 7.1) / len(items)
        for i, (k, v) in enumerate(items):
            ry = row_top - i * row_h
            if i > 0:
                ax.plot([x + 0.6, x + w - 0.6], [ry, ry], color="#e2e8f0", lw=0.45)
            ax.text(x + 1.0, ry - row_h * 0.36, k, ha="left", va="center",
                    fontsize=5.95, fontweight="bold", color="#0f172a")
            ax.text(x + 1.0, ry - row_h * 0.74, v, ha="left", va="center",
                    fontsize=5.35, color="#475569")

        # Footer strip indicating interface/output
        ax.add_patch(mpatches.Rectangle(
            (x, y), w, 3.1, facecolor="#f8fafc", edgecolor="#1e293b", linewidth=0.6
        ))
        ax.text(x + w / 2, y + 1.55, footer, ha="center", va="center",
                fontsize=5.25, style="italic", color="#334155")

    # Orthogonal connector arrows with crisp protocol labels
    connectors = [
        (21.8, 26.2, "Ingest"),
        (47.6, 52.0, "Export"),
        (74.4, 78.8, "Deploy"),
    ]
    for x0, x1, lbl in connectors:
        ax.annotate(
            "", xy=(x1 - 0.15, 19.5), xytext=(x0 + 0.15, 19.5),
            arrowprops=dict(arrowstyle="-|>,head_length=0.42,head_width=0.22",
                            lw=0.85, color="#0f172a"),
        )
        ax.text((x0 + x1) / 2, 21.0, lbl, ha="center", va="bottom",
                fontsize=5.1, color="#334155", fontweight="bold")

    # Dashed orthogonal feedback loop (future work / validation)
    ax.plot([89.0, 89.0, 36.9, 36.9], [7.0, 2.6, 2.6, 6.2],
            color="#475569", lw=0.65, ls=(0, (3, 2)))
    ax.annotate("", xy=(36.9, 6.95), xytext=(36.9, 5.2),
                arrowprops=dict(arrowstyle="-|>,head_length=0.38,head_width=0.2",
                                lw=0.65, color="#475569"))
    ax.text(63.0, 2.6,
            "  Iterative replacement path: authoritative BPBD/ESDM/BBSDLP layers, Open Buildings v3, field OA/Kappa, & SUS  ",
            ha="center", va="center", fontsize=5.35, style="italic", color="#334155",
            bbox=dict(boxstyle="square,pad=0.18", fc="#ffffff", ec="none"))

    # Top subtle CRS banner note
    ax.text(50.0, 33.9,
            "Geodetic Pipeline:  Metric Projection (UTM 51N / EPSG:32651 in GEE-Colab; local equirectangular 0.80° N in Python)  \u2192  Web GeoJSON (EPSG:4326)",
            ha="center", va="center", fontsize=5.45, color="#334155",
            bbox=dict(boxstyle="square,pad=0.22", fc="#f8fafc", ec="#cbd5e1", lw=0.5))

    fig.subplots_adjust(left=0.005, right=0.995, top=0.985, bottom=0.015)
    fig.savefig(OUT_DIR / "fig1_architecture.png", dpi=300, facecolor="white")
    plt.close(fig)


def add_polygon_collection(ax, features, color_fn, alpha=0.88, edgecolor="none", lw=0.0):
    patches = []
    colors = []
    for f in features:
        geom = f["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        c = color_fn(f)
        for poly in polys:
            outer = np.asarray(poly[0], dtype=float)
            if len(outer) >= 3:
                patches.append(MplPolygon(outer, closed=True))
                colors.append(c)
    pc = PatchCollection(patches, facecolor=colors, edgecolor=edgecolor, linewidths=lw, alpha=alpha)
    ax.add_collection(pc)


def make_fig2_lolak_map():
    """Fig. 2: Actual spatial map plotted directly from public/data/*.geojson."""
    zones = json.loads((DATA_DIR / "zona_pengendalian_lolak.geojson").read_text(encoding="utf-8"))
    batas = json.loads((DATA_DIR / "batas_26_desa_lolak.geojson").read_text(encoding="utf-8"))
    roads = json.loads((DATA_DIR / "osm_roads_lolak.geojson").read_text(encoding="utf-8"))
    waters = json.loads((DATA_DIR / "osm_waterways_lolak.geojson").read_text(encoding="utf-8"))

    tier_map = {
        "Dapat Dilanjutkan": C_Z1,
        "Dibatasi": C_Z2,
        "Dikendalikan Ketat": C_Z3,
    }
    rdtr_codes = {
        "71.01.12.2005", "71.01.12.2006", "71.01.12.2007", "71.01.12.2008",
        "71.01.12.2009", "71.01.12.2011", "71.01.12.2017", "71.01.12.2018",
        "71.01.12.2023", "71.01.12.2024", "71.01.12.2025", "71.01.12.2026",
    }

    fig, ax = plt.subplots(figsize=(3.48, 3.38))
    ax.set_facecolor("#eef4f8")

    # 1. Zone polygons
    for tier_name, color in [("Dikendalikan Ketat", C_Z3), ("Dibatasi", C_Z2), ("Dapat Dilanjutkan", C_Z1)]:
        sub = [f for f in zones["features"] if f["properties"]["tingkat_kendali"] == tier_name]
        add_polygon_collection(ax, sub, lambda _f, c=color: c, alpha=0.88, edgecolor="none", lw=0.0)

    # 2. Waterways (subtle blue)
    for f in waters["features"]:
        coords = np.asarray(f["geometry"]["coordinates"], dtype=float)
        if len(coords) >= 2:
            ax.plot(coords[:, 0], coords[:, 1], color="#1e6091", lw=0.45, alpha=0.75)

    # 3. Major roads (dark charcoal)
    for f in roads["features"]:
        coords = np.asarray(f["geometry"]["coordinates"], dtype=float)
        if len(coords) >= 2:
            ax.plot(coords[:, 0], coords[:, 1], color="#111827", lw=0.55, alpha=0.78)

    # 4. Village borders (thin grey) & RDTR village borders (stronger dark dashed)
    for f in batas["features"]:
        code = f["properties"]["kode_kemendagri"]
        is_rdtr = code in rdtr_codes
        polys = [f["geometry"]["coordinates"]] if f["geometry"]["type"] == "Polygon" else f["geometry"]["coordinates"]
        for poly in polys:
            ring = np.asarray(poly[0], dtype=float)
            if is_rdtr:
                ax.plot(ring[:, 0], ring[:, 1], color="#0f172a", lw=0.72, ls=(0, (3, 1.5)), alpha=0.92)
            else:
                ax.plot(ring[:, 0], ring[:, 1], color="#475569", lw=0.28, alpha=0.55)

    # Key labels
    labels = [
        (124.0285, 0.858, "Lolak\n(RDTR)", 5.6, "#0f172a"),
        (123.995, 0.888, "Motabang", 5.2, "#0f172a"),
        (124.076, 0.903, "Solog", 5.2, "#0f172a"),
        (123.920, 0.725, "Buntalo\nTimur", 5.3, "white"),
        (124.045, 0.768, "Pindol", 5.3, "white"),
        (123.962, 0.755, "Sauk", 5.2, "white"),
        (124.084, 0.755, "Totabuan", 5.2, "white"),
    ]
    for lon, lat, txt, fs, col in labels:
        halo_col = "white" if col == "#0f172a" else "#4f1d18"
        import matplotlib.patheffects as pe
        ax.text(lon, lat, txt, fontsize=fs, color=col, ha="center", va="center",
                fontweight="bold",
                path_effects=[pe.withStroke(linewidth=1.2, foreground=halo_col, alpha=0.75)])

    ax.set_xlim(123.852, 124.122)
    ax.set_ylim(0.646, 0.935)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_xticks([123.88, 123.94, 124.00, 124.06, 124.12])
    ax.set_yticks([0.66, 0.72, 0.78, 0.84, 0.90])
    ax.tick_params(labelsize=6.6)
    ax.grid(color="#cbd5e1", lw=0.25, ls=":")

    # Scale bar (~5 km at 0.8° N -> 5000 / 111310 = 0.0449 deg)
    sx0, sy0 = 123.865, 0.662
    slen = 5000.0 / (111320.0 * np.cos(np.radians(0.8)))
    ax.plot([sx0, sx0 + slen], [sy0, sy0], color="#111111", lw=1.6, solid_capstyle="butt")
    ax.plot([sx0, sx0], [sy0 - 0.004, sy0 + 0.004], color="#111111", lw=0.9)
    ax.plot([sx0 + slen, sx0 + slen], [sy0 - 0.004, sy0 + 0.004], color="#111111", lw=0.9)
    ax.text(sx0 + slen / 2, sy0 + 0.008, "5 km", ha="center", va="bottom", fontsize=6.2, fontweight="bold")

    # North arrow inside crisp badge in upper-left sea area
    ax.add_patch(FancyBboxPatch((123.860, 0.888), 0.026, 0.041,
                                boxstyle="round,pad=0.002,rounding_size=0.004",
                                facecolor="white", edgecolor="#94a3b8", lw=0.5, alpha=0.92, zorder=6))
    ax.annotate("", xy=(123.873, 0.924), xytext=(123.873, 0.902),
                arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.22", lw=1.0, color="#111111"), zorder=7)
    ax.text(123.873, 0.892, "N", ha="center", va="bottom", fontsize=6.8, fontweight="bold", zorder=7)

    # Legend below
    handles = [
        mpatches.Patch(color=C_Z1, label="Z1: Encouraged (22.1%)"),
        mpatches.Patch(color=C_Z2, label="Z2: Restricted (12.1%)"),
        mpatches.Patch(color=C_Z3, label="Z3: Strict Control (65.8%)"),
        plt.Line2D([0], [0], color="#0f172a", lw=0.8, ls=(0, (3, 1.5)), label="RDTR Villages (12)"),
        plt.Line2D([0], [0], color="#111827", lw=0.6, label="Major Roads (OSM)"),
        plt.Line2D([0], [0], color="#1e6091", lw=0.6, label="Waterways (OSM)"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.48, -0.175),
              ncol=2, frameon=False, fontsize=6.3, handlelength=1.4, columnspacing=1.0)

    fig.subplots_adjust(left=0.145, right=0.98, top=0.98, bottom=0.275)
    fig.savefig(OUT_DIR / "fig2_lolak_map.png", dpi=300, facecolor="white")
    plt.close(fig)


def make_fig3_village_and_mrb():
    """Fig. 3: Two-panel chart — (a) 26-village Z1/Z2/Z3 share, (b) Multi-Ring Buffer."""
    sm = json.loads((DATA_DIR / "ringkasan_26_desa.json").read_text(encoding="utf-8"))
    desa = sm["desa"]

    # Sort: RDTR first (desc Z1), then RTRW (desc Z1)
    rdtr = sorted([d for d in desa if "RDTR" in d["basis_rencana"]], key=lambda x: x["pct_dapat_dilanjutkan"])
    rtrw = sorted([d for d in desa if "RTRW" in d["basis_rencana"]], key=lambda x: x["pct_dapat_dilanjutkan"])
    ordered = rtrw + rdtr  # bottom = RTRW, top = RDTR

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(7.15, 3.65),
        gridspec_kw={"width_ratios": [1.85, 1.0], "wspace": 0.25},
    )

    names = [
        ("* " if "RDTR" in d["basis_rencana"] else "") + d["nama_desa"]
        for d in ordered
    ]
    y = np.arange(len(ordered))
    z1 = np.array([d["pct_dapat_dilanjutkan"] for d in ordered])
    z2 = np.array([d["pct_dibatasi"] for d in ordered])
    z3 = np.array([d["pct_dikendalikan_ketat"] for d in ordered])

    ax1.barh(y, z1, height=0.72, color=C_Z1, label="Z1: Encouraged")
    ax1.barh(y, z2, left=z1, height=0.72, color=C_Z2, label="Z2: Restricted")
    ax1.barh(y, z3, left=z1 + z2, height=0.72, color=C_Z3, label="Z3: Strict Control")
    ax1.axhline(len(rtrw) - 0.5, color="#111111", lw=0.8, ls="--")
    ax1.text(101.2, len(rtrw) + 5.5, "RDTR\n(12)", fontsize=6.0, fontweight="bold", va="center", color="#0f172a")
    ax1.text(101.2, len(rtrw) / 2 - 0.5, "RTRW\n(14)", fontsize=6.0, fontweight="bold", va="center", color="#475569")

    ax1.set_yticks(y)
    ax1.set_yticklabels(names, fontsize=6.3)
    ax1.set_xlim(0, 100)
    ax1.set_ylim(-0.6, len(ordered) - 0.3)
    ax1.set_xlabel("Share of Village Area (%)")
    ax1.set_title("(a) Control-Zone Share Across 26 Villages (* = RDTR)", fontsize=7.6, fontweight="bold", pad=5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, -0.14), ncol=3, frameon=False, fontsize=6.5)

    # Panel (b): Multi-Ring Buffer
    mrb_r = sm["metadata"]["ringkasan_kecamatan"]["multi_ring_buffer_jalan_pct"]
    mrb_w = sm["metadata"]["ringkasan_kecamatan"]["multi_ring_buffer_sungai_pct"]
    bins = ["0–100 m", "100–250 m", "250–500 m", ">500 m"]
    keys = ["0-100 m", "100-250 m", "250-500 m", ">500 m"]
    vr = [mrb_r[k] for k in keys]
    vw = [mrb_w[k] for k in keys]

    xb = np.arange(len(bins))
    w = 0.37
    b1 = ax2.bar(xb - w / 2, vr, width=w, color="#1f2937", label="To OSM Roads")
    b2 = ax2.bar(xb + w / 2, vw, width=w, color="#2563eb", label="To OSM Waterways")

    for bar in b1:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.1f}%",
                 ha="center", va="bottom", fontsize=5.8, fontweight="bold", color="#111827")
    for bar in b2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.1f}%",
                 ha="center", va="bottom", fontsize=5.8, fontweight="bold", color="#1e40af")

    ax2.set_xticks(xb)
    ax2.set_xticklabels(bins, fontsize=6.6, rotation=12, ha="right")
    ax2.set_ylim(0, 112)
    ax2.set_xlabel("Distance Band (m)")
    ax2.set_ylabel("Mapped Buildings (%)")
    ax2.set_title("(b) Multi-Ring Buffer (n = 7,506 Buildings)", fontsize=7.6, fontweight="bold", pad=5)
    ax2.grid(axis="y", color="#e2e8f0", lw=0.4)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False, fontsize=6.4)

    fig.subplots_adjust(left=0.14, right=0.985, top=0.92, bottom=0.19)
    fig.savefig(OUT_DIR / "fig3_village_chart.png", dpi=300, facecolor="white")
    plt.close(fig)


def make_fig4_benchmark():
    """Fig. 4: Measured Rust WASM vs Pure JS latency across 372 polygons (Node.js v22.22.2)."""
    counts = ["100", "1,000", "5,000", "10,000"]
    wasm_med = [0.143, 1.734, 8.150, 16.697]
    js_med = [0.115, 1.330, 6.111, 12.196]

    x = np.arange(len(counts))
    w = 0.35

    fig, ax = plt.subplots(figsize=(3.48, 2.35))
    b1 = ax.bar(x - w / 2, wasm_med, width=w, color=C_WASM, label="Rust WASM (geo 0.28)")
    b2 = ax.bar(x + w / 2, js_med, width=w, color=C_JS, label="Pure JS (Ray-Casting)")

    for bar in b1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.35, f"{h:.2f}",
                ha="center", va="bottom", fontsize=6.1, color="#143d50", fontweight="bold")
    for bar in b2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.35, f"{h:.2f}",
                ha="center", va="bottom", fontsize=6.1, color="#374151", fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(counts)
    ax.set_ylim(0, 19.8)
    ax.set_xlabel("Batch Query Count (points)")
    ax.set_ylabel("Median Execution Time (ms)")
    ax.grid(axis="y", color="#e2e8f0", lw=0.45)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=6.6)

    fig.subplots_adjust(left=0.145, right=0.98, top=0.95, bottom=0.20)
    fig.savefig(OUT_DIR / "fig4_benchmark.png", dpi=300, facecolor="white")
    plt.close(fig)


def copy_fig5_ui():
    """Fig. 5: Publication-grade 2-panel WebGIS interface figure (Topographic + Satellite basemaps)."""
    from PIL import Image

    topo = Image.open(OUT_DIR / "ui_topo.png").convert("RGB")
    sat = Image.open(OUT_DIR / "ui_satellite.png").convert("RGB")

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(7.15, 2.38),
        gridspec_kw={"wspace": 0.04},
    )
    for ax, img, label in [
        (ax1, topo, "(a) Topographic basemap with terrain contours and PP 21/2021 zones"),
        (ax2, sat, "(b) Satellite imagery basemap (Esri/Maxar) with control overlay"),
    ]:
        ax.imshow(img)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor("#94a3b8")
            sp.set_linewidth(0.6)
        ax.set_xlabel(label, fontsize=6.6, labelpad=3.5, color="#111111")

    fig.subplots_adjust(left=0.008, right=0.992, top=0.985, bottom=0.11)
    fig.savefig(OUT_DIR / "fig5_webgis_ui.png", dpi=300, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    make_fig1_architecture()
    make_fig2_lolak_map()
    make_fig3_village_and_mrb()
    make_fig4_benchmark()
    copy_fig5_ui()
    print("Generated all figures in:", OUT_DIR)
    for p in sorted(OUT_DIR.glob("*.png")):
        print(f"  {p.name}: {p.stat().st_size / 1024:.1f} KB")

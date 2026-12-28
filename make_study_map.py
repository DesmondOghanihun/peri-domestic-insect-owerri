import os
import zipfile
import requests
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patheffects as path_effects
from matplotlib.patches import Patch, Circle, Rectangle
from matplotlib.lines import Line2D
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
import contextily as ctx

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
PRIMARY_BASEMAP = ctx.providers.OpenStreetMap.Mapnik
CUSTOM_HEADERS = {"User-Agent": "Mozilla/5.0 (OwerriInsectStudyMap/1.0)"}

NIGERIA_COUNTRY_PATH = os.path.join(DATA_DIR, "gadm41_NGA_0.shp")
NIGERIA_STATES_PATH = os.path.join(DATA_DIR, "gadm41_NGA_1.shp")
LGA_BOUNDARY_PATH = os.path.join(DATA_DIR, "gadm41_NGA_2.shp")

STUDY_AREA_BBOX = {"west": 6.94, "south": 5.37, "east": 7.12, "north": 5.56}
MUNICIPAL_CENTER = (5.485000, 7.035000)
LABEL_HALO = [path_effects.withStroke(linewidth=3.8, foreground="white"), path_effects.Normal()]

LOCATIONS = {
    "Alvan Shell Camp":  (5.500205, 7.026223, "Owerri Municipal", "o", "#1f77b4"),
    "Lagos Street":      (5.475347, 7.034890, "Owerri Municipal", "o", "#1f77b4"),
    "Umezuruike Street": (5.483000, 7.040000, "Owerri Municipal", "o", "#1f77b4"),
    "Avu":               (5.446738, 6.967347, "Owerri West", "s", "#2ca02c"),
    "Nekede":            (5.470578, 7.013482, "Owerri West", "s", "#2ca02c"),
    "Ihiagwa":           (5.395272, 7.008955, "Owerri West", "s", "#2ca02c"),
    "Orji":              (5.526105, 7.059807, "Owerri North", "^", "#d62728"),
    "Naze":              (5.439713, 7.080498, "Owerri North", "^", "#d62728"),
    "Agbala":            (5.443153, 7.085185, "Owerri North", "^", "#d62728"),
}

LABEL_OFFSETS = {
    "Agbala": (0.0045, -0.0040),
    "Naze": (-0.0060, -0.0040),
    "Ihiagwa": (0.0050, -0.0030),
    "Avu": (-0.0060, 0.0030),
    "Orji": (0.0050, 0.0025),
    "Lagos Street": (-0.0055, -0.0035),
    "Umezuruike Street": (0.0055, 0.0025),
}

def load_gadm_boundaries():
    if not (os.path.exists(NIGERIA_COUNTRY_PATH) and os.path.exists(NIGERIA_STATES_PATH) and os.path.exists(LGA_BOUNDARY_PATH)):
        url = "https://geodata." + "ucdavis.edu/gadm/gadm4.1/shp/gadm41_NGA_shp.zip"
        zip_path = os.path.join(DATA_DIR, "gadm41_NGA_shp.zip")
        print("Downloading GADM v4.1 Nigeria shapefiles (~3.5 MB)...")
        r = requests.get(url, stream=True, timeout=120)
        r.raise_for_status()
        with open(zip_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(DATA_DIR)
        os.remove(zip_path)
        print("Extracted GADM shapefiles to data/.")
    ng = gpd.read_file(NIGERIA_COUNTRY_PATH)
    st = gpd.read_file(NIGERIA_STATES_PATH)
    lg = gpd.read_file(LGA_BOUNDARY_PATH)
    imo = st[st["NAME_1"].str.lower() == "imo"].copy()
    ow = lg[(lg["NAME_1"].str.lower() == "imo") & (lg["NAME_2"].str.contains("Owerri", case=False, na=False))].copy()
    print(f"Loaded Nigeria, {len(st)} states (Imo highlighted), and {len(ow)} Owerri LGAs.")
    return ng, st, imo, ow

def draw_compass_rose(ax_parent):
    ax_c = inset_axes(ax_parent, width="12%", height="15%", loc="upper right", borderpad=1.0)
    ax_c.set_xlim(-1, 1); ax_c.set_ylim(-1, 1); ax_c.set_aspect("equal"); ax_c.axis("off")
    ax_c.add_patch(Circle((0, 0), 0.93, facecolor="#1C2833", edgecolor="#F0F0F0", linewidth=2.0, alpha=0.92, zorder=1))
    ax_c.fill((0, 0.18, 0, -0.18, 0), (0, 0.30, 0.80, 0.30, 0), color="#E74C3C", zorder=4)
    for px, py in [((0, 0.14, 0, -0.14, 0), (0, -0.22, -0.72, -0.22, 0)), ((0, 0.22, 0.72, 0.22, 0), (0, 0.14, 0, -0.14, 0)), ((0, -0.22, -0.72, -0.22, 0), (0, 0.14, 0, -0.14, 0))]:
        ax_c.fill(px, py, color="#7F8C8D", zorder=4)
    for dx, dy, lbl, fs, col in [(0, 0.92, "N", 16, "#E74C3C"), (0, -0.92, "S", 12, "#FFFFFF"), (0.92, 0, "E", 12, "#FFFFFF"), (-0.92, 0, "W", 12, "#FFFFFF")]:
        ax_c.text(dx, dy, lbl, fontsize=fs, ha="center", va="center", fontweight="bold", color=col, zorder=7)

def draw_scale_bar(ax, west, south, north):
    km_per_deg = 111.32 * np.cos(np.radians((south + north) / 2))
    scale_deg = 4.0 / km_per_deg
    sb_x, sb_y, sb_h, seg_w = west + 0.012, south + 0.014, 0.0028, scale_deg / 4
    for k in range(4):
        ax.add_patch(Rectangle((sb_x + k * seg_w, sb_y), seg_w, sb_h, facecolor="white" if k % 2 == 0 else "#2C3E50", edgecolor="black", linewidth=1.0, zorder=28))
    for k in range(5):
        t = ax.text(sb_x + k * seg_w, sb_y - 0.0022, str(k), fontsize=12, ha="center", va="top", fontweight="bold", zorder=29)
        t.set_path_effects(LABEL_HALO)
    tt = ax.text(sb_x + scale_deg / 2, sb_y + sb_h + 0.0022, "Kilometers (km)", fontsize=12.5, ha="center", va="bottom", fontweight="bold", zorder=29)
    tt.set_path_effects(LABEL_HALO)
def deg_fmt(dd, axis_type):
    d = int(abs(dd))
    m = (abs(dd) - d) * 60
    s = ("E" if dd >= 0 else "W") if axis_type == "lon" else ("N" if dd >= 0 else "S")
    return f"{d}°{m:.1f}'{s}"

def plot_owerri_panel(ax, states_gdf, owerri_lgas, show_lga_labels=True, m_scale=1.0, f_scale=1.0):
    west, south, east, north = STUDY_AREA_BBOX["west"], STUDY_AREA_BBOX["south"], STUDY_AREA_BBOX["east"], STUDY_AREA_BBOX["north"]
    ax.set_xlim(west, east); ax.set_ylim(south, north)
    ctx.add_basemap(ax, crs="EPSG:4326", source=PRIMARY_BASEMAP, headers=CUSTOM_HEADERS, zoom=13, zorder=0, attribution="")
    states_gdf.boundary.plot(ax=ax, color="#8E44AD", linewidth=2.6, linestyle="-.", alpha=0.85, zorder=2)
    owerri_lgas.boundary.plot(ax=ax, color="#1A252F", linewidth=2.2, linestyle="--", alpha=0.9, zorder=3)
    if show_lga_labels:
        for _, row in owerri_lgas.iterrows():
            pt = row.geometry.representative_point()
            if west <= pt.x <= east and south <= pt.y <= north:
                lt = ax.text(pt.x, pt.y, row["NAME_2"].upper(), fontsize=12.5 * f_scale, color="#1A252F", style="italic", fontweight="bold", ha="center", va="center", zorder=4)
                lt.set_path_effects(LABEL_HALO)
    for name, (lat, lon, lga, marker, color) in LOCATIONS.items():
        ax.scatter(lon, lat, s=320 * m_scale, marker=marker, color=color, edgecolors="black", linewidths=1.8, zorder=10)
        dx, dy = LABEL_OFFSETS.get(name, (0.005, 0.003))
        lbl = ax.annotate(name, (lon + dx, lat + dy), fontsize=13.0 * f_scale, fontweight="bold", color="#000000", ha="left" if dx >= 0 else "right", va="bottom" if dy >= 0 else "top", zorder=11)
        lbl.set_path_effects(LABEL_HALO)
    c_lat, c_lon = MUNICIPAL_CENTER
    ax.scatter(c_lon, c_lat, s=520 * m_scale, marker="*", color="gold", edgecolors="black", linewidths=1.6, zorder=12)
    cl = ax.annotate("Owerri Municipal\n(center)", (c_lon, c_lat), xytext=(c_lon + 0.014, c_lat - 0.017), fontsize=12.5 * f_scale, fontweight="bold", arrowprops=dict(arrowstyle="->", color="black", lw=1.6), zorder=13)
    cl.set_path_effects(LABEL_HALO)
    xt = np.linspace(west + 0.02, east - 0.02, 5); yt = np.linspace(south + 0.02, north - 0.02, 5)
    ax.set_xticks(xt); ax.set_xticklabels([deg_fmt(t, "lon") for t in xt], fontsize=12.5 * f_scale, fontweight="bold")
    ax.set_yticks(yt); ax.set_yticklabels([deg_fmt(t, "lat") for t in yt], fontsize=12.5 * f_scale, fontweight="bold")
    ax.set_xlabel("Longitude", fontsize=14.5 * f_scale, fontweight="bold", labelpad=10)
    ax.set_ylabel("Latitude", fontsize=14.5 * f_scale, fontweight="bold", labelpad=10)
    ax.grid(True, linestyle="--", alpha=0.35, color="#555555", zorder=2)
    ax.set_aspect(1.0 / np.cos(np.radians(5.46)))

nigeria_gdf, states_gdf, imo_gdf, owerri_lgas = load_gadm_boundaries()
legend_items = (
    Line2D((0,), (0,), marker="o", color="w", label="Owerri Municipal", markerfacecolor="#1f77b4", markersize=14, markeredgecolor="black", markeredgewidth=1.5),
    Line2D((0,), (0,), marker="s", color="w", label="Owerri West", markerfacecolor="#2ca02c", markersize=14, markeredgecolor="black", markeredgewidth=1.5),
    Line2D((0,), (0,), marker="^", color="w", label="Owerri North", markerfacecolor="#d62728", markersize=14, markeredgecolor="black", markeredgewidth=1.5),
    Line2D((0,), (0,), marker="*", color="w", label="Municipal center", markerfacecolor="gold", markersize=18, markeredgecolor="black", markeredgewidth=1.5),
    Patch(facecolor="none", edgecolor="#1A252F", linewidth=2.0, linestyle="--", label="LGA Boundary (GADM)"),
    Patch(facecolor="none", edgecolor="#8E44AD", linewidth=2.4, linestyle="-.", label="State Boundary (GADM)"),
)

fig1, ax1 = plt.subplots(figsize=(12.5, 11))
plot_owerri_panel(ax1, states_gdf, owerri_lgas, show_lga_labels=True)
draw_compass_rose(ax1); draw_scale_bar(ax1, STUDY_AREA_BBOX["west"], STUDY_AREA_BBOX["south"], STUDY_AREA_BBOX["north"])
ax1.legend(handles=legend_items, loc="lower right", fontsize=12, frameon=True, facecolor="white", framealpha=0.95, edgecolor="black")
ax1.set_title("Study Locations in Owerri, Imo State, Nigeria", fontsize=17, fontweight="bold", pad=14)
plt.tight_layout(); fig1.savefig("fig_study_map.png", dpi=300, bbox_inches="tight")
print("Saved: fig_study_map.png")

fig2 = plt.figure(figsize=(16, 8))
gs = gridspec.GridSpec(1, 2, width_ratios=(2.3, 1.0), wspace=0.12)
ax_m = fig2.add_subplot(gs[0])
plot_owerri_panel(ax_m, states_gdf, owerri_lgas, show_lga_labels=False, m_scale=0.9, f_scale=0.95)
draw_compass_rose(ax_m); draw_scale_bar(ax_m, STUDY_AREA_BBOX["west"], STUDY_AREA_BBOX["south"], STUDY_AREA_BBOX["north"])
ax_m.legend(handles=legend_items, loc="lower right", fontsize=10.5, frameon=True, facecolor="white", framealpha=0.95, edgecolor="black")
ax_m.set_title("Sampling Locations (Owerri, Imo State)", fontsize=15, fontweight="bold", pad=12)

ax_in = fig2.add_subplot(gs[1])
states_gdf.plot(ax=ax_in, color="#F2F4F4", edgecolor="#7F8C8D", linewidth=0.8, zorder=1)
nigeria_gdf.boundary.plot(ax=ax_in, color="#1A252F", linewidth=1.8, zorder=2)
imo_gdf.plot(ax=ax_in, color="#E74C3C", edgecolor="#922B21", linewidth=1.8, alpha=0.85, zorder=3)
c_lat, c_lon = MUNICIPAL_CENTER
ax_in.scatter(c_lon, c_lat, s=240, marker="*", color="gold", edgecolors="black", linewidths=1.2, zorder=5)
il = ax_in.annotate("Imo State\n(Owerri)", (c_lon, c_lat), xytext=(c_lon + 1.8, c_lat + 1.8), fontsize=12.5, fontweight="bold", arrowprops=dict(arrowstyle="->", color="black", lw=1.5), zorder=6)
il.set_path_effects(LABEL_HALO)
ax_in.set_xlim(2.4, 15.0); ax_in.set_ylim(4.0, 14.2); ax_in.set_xticks(()); ax_in.set_yticks(())
ax_in.set_aspect(1.0 / np.cos(np.radians(9.0)))
ax_in.set_title("Nigeria & Imo State Context", fontsize=15, fontweight="bold", pad=12)
fig2.savefig("fig_study_map_inset.png", dpi=300, bbox_inches="tight")
print("Saved: fig_study_map_inset.png")
plt.show()

"""
make_study_map.py
Generates the study location map for Owerri, Imo State, Nigeria.
Uses the coordinates reported in the Materials and Methods section.

Coordinates (from Materials and Methods):
  Owerri Municipal center: 5.485 N, 7.035 E
  Alvan Shell Camp:        5.500205 N, 7.026223 E
  Lagos Street:            5.475347 N, 7.034890 E
  Umezuruike Street:       5.483 N, 7.040 E   (approx, municipal)
  Avu:                     5.446738 N, 6.967347 E
  Nekede:                  5.470578 N, 7.013482 E
  Ihiagwa:                 5.395272 N, 7.008955 E
  Orji:                    5.526105 N, 7.059807 E
  Naze:                    5.439713 N, 7.080498 E
  Agbala:                  5.443153 N, 7.085185 E

Outputs:
  fig_study_map.png  (300 dpi, publication-ready)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
import numpy as np

# ------------------------------------------------------------------
# Coordinates
# ------------------------------------------------------------------
locations = {
    # Owerri Municipal
    "Alvan Shell Camp":   (5.500205, 7.026223, "Owerri Municipal", "o", "#1f77b4"),
    "Lagos Street":       (5.475347, 7.034890, "Owerri Municipal", "o", "#1f77b4"),
    "Umezuruike Street":  (5.483000, 7.040000, "Owerri Municipal", "o", "#1f77b4"),
    # Owerri West
    "Avu":                (5.446738, 6.967347, "Owerri West", "s", "#2ca02c"),
    "Nekede":             (5.470578, 7.013482, "Owerri West", "s", "#2ca02c"),
    "Ihiagwa":            (5.395272, 7.008955, "Owerri West", "s", "#2ca02c"),
    # Owerri North
    "Orji":               (5.526105, 7.059807, "Owerri North", "^", "#d62728"),
    "Naze":               (5.439713, 7.080498, "Owerri North", "^", "#d62728"),
    "Agbala":             (5.443153, 7.085185, "Owerri North", "^", "#d62728"),
}

# LGA bounding boxes (approximate, drawn for context only)
lga_boxes = {
    "Owerri Municipal": (5.465, 5.505, 7.020, 7.050),
    "Owerri West":      (5.380, 5.490, 6.950, 7.040),
    "Owerri North":     (5.430, 5.545, 7.050, 7.100),
}

# ------------------------------------------------------------------
# Map 1: Main study location map
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 10))

# Draw LGA context boxes
for lga, (lat_min, lat_max, lon_min, lon_max) in lga_boxes.items():
    rect = Rectangle((lon_min, lat_min), lon_max - lon_min, lat_max - lat_min,
                     linewidth=1.2, edgecolor="gray", facecolor="none",
                     linestyle="--", alpha=0.6)
    ax.add_patch(rect)
    ax.text(lon_min + 0.002, lat_max - 0.003, lga,
            fontsize=9, color="gray", style="italic", va="top")

# Plot locations
for name, (lat, lon, lga, marker, color) in locations.items():
    ax.scatter(lon, lat, s=180, marker=marker, color=color,
               edgecolors="black", linewidths=1.0, zorder=5)
    # Offset labels to avoid overlap
    if name == "Agbala":
        dx, dy = 0.004, -0.004
    elif name == "Naze":
        dx, dy = -0.006, -0.004
    elif name == "Ihiagwa":
        dx, dy = 0.004, -0.003
    elif name == "Avu":
        dx, dy = -0.006, 0.002
    elif name == "Orji":
        dx, dy = 0.004, 0.002
    else:
        dx, dy = 0.004, 0.002
    ax.annotate(name, (lon + dx, lat + dy), fontsize=9.5,
                ha="left" if dx >= 0 else "right",
                va="bottom" if dy >= 0 else "top",
                fontweight="semibold", zorder=6)

# Mark Owerri Municipal center
ax.scatter(7.035, 5.485, s=350, marker="*", color="gold",
           edgecolors="black", linewidths=1.2, zorder=7)
ax.annotate("Owerri Municipal\n(center)", (7.035, 5.485),
            xytext=(7.045, 5.470), fontsize=10, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="black", lw=1.0),
            zorder=8)

# Legend
legend_elements = [
    plt.Line2D([0], [0], marker="o", color="w", label="Owerri Municipal",
               markerfacecolor="#1f77b4", markersize=12, markeredgecolor="black"),
    plt.Line2D([0], [0], marker="s", color="w", label="Owerri West",
               markerfacecolor="#2ca02c", markersize=12, markeredgecolor="black"),
    plt.Line2D([0], [0], marker="^", color="w", label="Owerri North",
               markerfacecolor="#d62728", markersize=12, markeredgecolor="black"),
    plt.Line2D([0], [0], marker="*", color="w", label="Municipal center",
               markerfacecolor="gold", markersize=16, markeredgecolor="black"),
]
ax.legend(handles=legend_elements, loc="lower right", fontsize=10,
          frameon=True, framealpha=0.95, edgecolor="gray")

# Axis labels and grid
ax.set_xlabel("Longitude (°E)", fontsize=12)
ax.set_ylabel("Latitude (°N)", fontsize=12)
ax.set_title("Study Locations in Owerri, Imo State, Nigeria", fontsize=14, fontweight="bold")
ax.set_xlim(6.94, 7.12)
ax.set_ylim(5.37, 5.56)
ax.grid(alpha=0.25, linestyle=":")
ax.set_aspect(1.0 / np.cos(np.radians(5.46)))  # correct aspect at ~5.5 N

# Scale bar (approx; 0.01 degree lon ~ 1.11 km at 5.46N)
scale_x0, scale_y0 = 6.95, 5.385
scale_deg = 0.01  # ~1.1 km
ax.plot([scale_x0, scale_x0 + scale_deg], [scale_y0, scale_y0],
        color="black", lw=3)
ax.text(scale_x0 + scale_deg / 2, scale_y0 + 0.003,
        "~1.1 km", ha="center", fontsize=9, fontweight="bold")

# North arrow
ax.annotate("N", xy=(7.105, 5.545), xytext=(7.105, 5.525),
            ha="center", fontsize=12, fontweight="bold",
            arrowprops=dict(arrowstyle="-|>", color="black", lw=2))

plt.tight_layout()
plt.savefig("fig_study_map.png", dpi=300, bbox_inches="tight")
plt.close()
print("Saved: fig_study_map.png")


# ------------------------------------------------------------------
# Map 2: Study location with inset (Nigeria/Imo State context)
# ------------------------------------------------------------------
fig, (ax_main, ax_inset) = plt.subplots(
    1, 2, figsize=(13, 6),
    gridspec_kw={"width_ratios": [2.2, 1.0]}
)

# Main panel (same as above but smaller)
for name, (lat, lon, lga, marker, color) in locations.items():
    ax_main.scatter(lon, lat, s=120, marker=marker, color=color,
                    edgecolors="black", linewidths=0.8, zorder=5)
    ax_main.annotate(name, (lon + 0.004, lat + 0.002), fontsize=8.5, zorder=6)
ax_main.scatter(7.035, 5.485, s=300, marker="*", color="gold",
                edgecolors="black", zorder=7)
ax_main.set_xlim(6.94, 7.12)
ax_main.set_ylim(5.37, 5.56)
ax_main.set_xlabel("Longitude (°E)", fontsize=10)
ax_main.set_ylabel("Latitude (°N)", fontsize=10)
ax_main.set_title("Sampling locations (Owerri)", fontsize=11, fontweight="bold")
ax_main.grid(alpha=0.25, linestyle=":")
ax_main.set_aspect(1.0 / np.cos(np.radians(5.46)))

# Inset: Nigeria outline (simplified) with Imo State marker
ax_inset.set_xlim(2.5, 15.0)
ax_inset.set_ylim(4.0, 14.0)
ax_inset.set_xticks([])
ax_inset.set_yticks([])
ax_inset.set_title("Nigeria context", fontsize=10, fontweight="bold")
# Approximate Nigeria border box
ax_inset.plot([3.0, 14.5, 14.5, 12.5, 9.5, 6.5, 3.0, 3.0],
              [6.5, 6.5, 9.0, 12.5, 13.8, 13.8, 12.0, 6.5],
              color="black", lw=1.0, alpha=0.5)
ax_inset.scatter(7.03, 5.48, s=120, marker="*", color="red",
                 edgecolors="black", zorder=5)
ax_inset.annotate("Imo State\n(Owerri)", (7.03, 5.48), xytext=(8.5, 7.0),
                  fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
ax_inset.set_aspect(1.0 / np.cos(np.radians(9.0)))

plt.tight_layout()
plt.savefig("fig_study_map_inset.png", dpi=300, bbox_inches="tight")
plt.close()
print("Saved: fig_study_map_inset.png")
"""
make_pipeline_diagram.py
Generates Figure 2: ICT pipeline architecture schematic.
Output: fig_pipeline_diagram.png (300 dpi)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

fig, ax = plt.subplots(figsize=(12, 7))
ax.set_xlim(0, 12)
ax.set_ylim(0, 7)
ax.axis("off")

# Stage boxes: (x, y, width, height, title, subtitle, color)
stages = [
    (0.3, 5.2, 2.2, 1.1, "Input Data",
     "insect_abundance.csv\nweather_daily.csv\nhospital_monthly.csv", "#e8f4f8"),
    (2.9, 5.2, 2.2, 1.1, "External APIs",
     "NASA POWER\n(REST)\nCHIRPS v3.0\n(COG)", "#fef4e8"),
    (5.5, 5.2, 2.2, 1.1, "Alignment",
     "Sliding-window\ncross-correlation\n(-30 to +30 days)", "#e8f8e8"),
    (8.1, 5.2, 2.2, 1.1, "Integration",
     "Period-block\naggregation\n+ merge", "#f4e8f8"),
    (2.9, 2.8, 2.2, 1.1, "Exploration",
     "Diversity indices\nMatrices\nHeatmaps", "#f8e8e8"),
    (5.5, 2.8, 2.2, 1.1, "Modeling",
     "M0–M3\nMixed-effects\nAIC/BIC", "#e8f0f8"),
    (8.1, 2.8, 2.2, 1.1, "Visualization",
     "Figures 3–11\nPublication-ready\n300 dpi", "#f8f8e8"),
]

for (x, y, w, h, title, subtitle, color) in stages:
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle="round,pad=0.05,rounding_size=0.15",
                         facecolor=color, edgecolor="black", linewidth=1.2)
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.2, title, ha="center", va="top",
            fontsize=10, fontweight="bold")
    ax.text(x + w / 2, y + h - 0.5, subtitle, ha="center", va="top",
            fontsize=8.5, style="italic")

# Arrows
arrows = [
    ((2.5, 5.75), (2.9, 5.75)),   # Input -> APIs
    ((5.1, 5.75), (5.5, 5.75)),   # APIs -> Alignment
    ((7.7, 5.75), (8.1, 5.75)),   # Alignment -> Integration
    ((9.2, 5.2), (9.2, 4.0)),     # Integration -> Visualization (down)
    ((8.1, 3.35), (7.7, 3.35)),   # Visualization -> Modeling (left)
    ((5.5, 3.35), (5.1, 3.35)),   # Modeling -> Exploration (left)
]
for (x1, y1), (x2, y2) in arrows:
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.5))

# Top label
ax.text(6.0, 6.7, "ICT Pipeline Architecture", ha="center", va="center",
        fontsize=14, fontweight="bold")
ax.text(6.0, 6.4, "Modular Python workflow (run_all.py orchestrates all stages)",
        ha="center", va="center", fontsize=10, style="italic")

# Bottom label
ax.text(6.0, 0.5, "All stages version-controlled on GitHub with pip-freeze environment",
        ha="center", va="center", fontsize=9, style="italic")

plt.tight_layout()
plt.savefig("fig_pipeline_diagram.png", dpi=300, bbox_inches="tight")
plt.close()
print("Saved: fig_pipeline_diagram.png")
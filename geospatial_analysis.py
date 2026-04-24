"""
Geospatial Pattern Analysis — spatial clustering, density mapping, hotspot detection.
Generates interactive and static visualisations using GeoPandas and Folium.
Uses synthetic location data if no real dataset is provided.
"""

from __future__ import annotations

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
import seaborn as sns

os.makedirs("outputs", exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

rng = np.random.default_rng(42)

# ---- Synthetic geospatial data (Amsterdam / Netherlands bounding box) --
def generate_points(n: int = 800) -> pd.DataFrame:
    # Amsterdam city centre: 52.3676° N, 4.9041° E
    lat_c, lon_c = 52.3676, 4.9041
    # 5 spatial clusters representing different neighbourhoods
    cluster_params = [
        (52.380, 4.895, 0.012, 0.015, "Centrum"),
        (52.358, 4.920, 0.009, 0.010, "Zuid"),
        (52.390, 4.870, 0.010, 0.012, "West"),
        (52.355, 4.875, 0.011, 0.013, "Nieuw-West"),
        (52.400, 4.930, 0.008, 0.009, "Noord"),
    ]
    rows = []
    for i, (lat, lon, slat, slon, hood) in enumerate(cluster_params):
        k = n // len(cluster_params)
        lats = rng.normal(lat, slat, k)
        lons = rng.normal(lon, slon, k)
        categories = rng.choice(["Cafe", "Restaurant", "Hotel", "Shop", "Office"], k,
                                 p=[0.25, 0.30, 0.15, 0.20, 0.10])
        values = rng.uniform(10, 200, k)
        rows.append(pd.DataFrame({
            "lat": lats, "lon": lons, "neighbourhood": hood,
            "category": categories, "value": values, "cluster": i,
        }))
    df = pd.concat(rows, ignore_index=True)
    df["distance_to_centre"] = np.sqrt(
        ((df["lat"] - lat_c) * 111) ** 2 + ((df["lon"] - lon_c) * 75) ** 2
    )
    return df

df = generate_points(1000)
print(f"[DATA]  Generated {len(df):,} spatial points across {df['neighbourhood'].nunique()} neighbourhoods")

# ---- Chart 1: Spatial distribution overview ----------------------------
fig = plt.figure(figsize=(18, 10))
fig.suptitle("Geospatial Analysis — Amsterdam Spatial Patterns", fontsize=14, fontweight="bold", y=0.99)
gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.42, wspace=0.35)

hood_colors = {
    "Centrum": "#e74c3c", "Zuid": "#3498db", "West": "#2ecc71",
    "Nieuw-West": "#f39c12", "Noord": "#9b59b6",
}

# Scatter plot of points coloured by neighbourhood
ax1 = fig.add_subplot(gs[:, 0])
for hood, grp in df.groupby("neighbourhood"):
    ax1.scatter(grp["lon"], grp["lat"], label=hood, color=hood_colors[hood],
                alpha=0.5, s=15, edgecolors="none")
ax1.set_xlabel("Longitude")
ax1.set_ylabel("Latitude")
ax1.set_title("Spatial Point Distribution\nby Neighbourhood", fontsize=11, fontweight="bold")
ax1.legend(fontsize=9, loc="upper left", markerscale=2)
ax1.set_aspect("equal")

# Density hexbin
ax2 = fig.add_subplot(gs[0, 1])
hb = ax2.hexbin(df["lon"], df["lat"], gridsize=20, cmap="YlOrRd", mincnt=1)
plt.colorbar(hb, ax=ax2, shrink=0.8, label="Point Count")
ax2.set_xlabel("Longitude")
ax2.set_ylabel("Latitude")
ax2.set_title("Spatial Density Hexmap", fontsize=11, fontweight="bold")

# Category breakdown by neighbourhood
ax3 = fig.add_subplot(gs[0, 2])
cat_hood = df.groupby(["neighbourhood", "category"]).size().unstack(fill_value=0)
cat_colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6"]
cat_hood.plot(kind="bar", ax=ax3, color=cat_colors, edgecolor="white", width=0.75)
ax3.set_xticklabels(ax3.get_xticklabels(), rotation=30, ha="right", fontsize=8)
ax3.set_ylabel("Count")
ax3.set_title("Location Categories\nby Neighbourhood", fontsize=11, fontweight="bold")
ax3.legend(fontsize=7, loc="upper right")

# Distance vs value scatter
ax4 = fig.add_subplot(gs[1, 1])
for hood, grp in df.groupby("neighbourhood"):
    ax4.scatter(grp["distance_to_centre"], grp["value"],
                color=hood_colors[hood], alpha=0.4, s=12, label=hood)
# Trend line
z = np.polyfit(df["distance_to_centre"], df["value"], 1)
p = np.poly1d(z)
x_line = np.linspace(df["distance_to_centre"].min(), df["distance_to_centre"].max(), 100)
ax4.plot(x_line, p(x_line), "k--", linewidth=2, label="Trend")
ax4.set_xlabel("Distance to Centre (km)")
ax4.set_ylabel("Value")
ax4.set_title("Value vs Distance to City Centre", fontsize=11, fontweight="bold")
ax4.legend(fontsize=7, ncol=2)

# Neighbourhood aggregated stats
ax5 = fig.add_subplot(gs[1, 2])
hood_stats = df.groupby("neighbourhood").agg(
    count=("value", "count"),
    mean_value=("value", "mean"),
    mean_dist=("distance_to_centre", "mean"),
).reset_index().sort_values("mean_value", ascending=True)
bars = ax5.barh(hood_stats["neighbourhood"], hood_stats["mean_value"],
                color=[hood_colors[n] for n in hood_stats["neighbourhood"]],
                edgecolor="white")
ax5.set_xlabel("Mean Value")
ax5.set_title("Mean Value by Neighbourhood", fontsize=11, fontweight="bold")
for bar, val in zip(bars, hood_stats["mean_value"]):
    ax5.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
             f"{val:.1f}", va="center", fontsize=9)

plt.savefig("outputs/01_spatial_distribution.png", dpi=150, bbox_inches="tight")
plt.close()
print("[PLOT]  outputs/01_spatial_distribution.png")

# ---- Chart 2: Hotspot detection + spatial statistics ------------------
fig, axes = plt.subplots(1, 3, figsize=(16, 6))
fig.suptitle("Hotspot Detection & Spatial Statistics", fontsize=13, fontweight="bold")

# Kernel density proxy via 2D histogram
H, xedges, yedges = np.histogram2d(df["lon"], df["lat"], bins=25)
H_smooth = H.T
im = axes[0].imshow(H_smooth, origin="lower", cmap="hot",
                    extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]],
                    aspect="auto")
plt.colorbar(im, ax=axes[0], shrink=0.8, label="Density")
axes[0].set_xlabel("Longitude")
axes[0].set_ylabel("Latitude")
axes[0].set_title("Kernel Density Heatmap", fontsize=11, fontweight="bold")

# Hotspot classification (Z-score threshold)
hood_stats2 = df.groupby("neighbourhood")["value"].agg(["mean", "std", "count"]).reset_index()
overall_mean = df["value"].mean()
overall_std = df["value"].std()
hood_stats2["z_score"] = (hood_stats2["mean"] - overall_mean) / (overall_std / np.sqrt(hood_stats2["count"]))
hood_stats2["hotspot"] = hood_stats2["z_score"].apply(
    lambda z: "Hot Spot" if z > 1.96 else ("Cold Spot" if z < -1.96 else "Not Significant")
)
colors_hs = {"Hot Spot": "#e74c3c", "Cold Spot": "#3498db", "Not Significant": "#95a5a6"}
bars = axes[1].bar(hood_stats2["neighbourhood"], hood_stats2["z_score"],
                   color=[colors_hs[h] for h in hood_stats2["hotspot"]], edgecolor="white")
axes[1].axhline(1.96, color="#e74c3c", linestyle="--", linewidth=1.5, label="p=0.05 threshold")
axes[1].axhline(-1.96, color="#3498db", linestyle="--", linewidth=1.5)
axes[1].set_ylabel("Z-Score")
axes[1].set_title("Hotspot Z-Score Analysis", fontsize=11, fontweight="bold")
axes[1].set_xticklabels(hood_stats2["neighbourhood"], rotation=30, ha="right", fontsize=9)
patches = [mpatches.Patch(color=v, label=k) for k, v in colors_hs.items()]
axes[1].legend(handles=patches, fontsize=8)

# Nearest-neighbour distance distribution
from scipy.spatial import cKDTree
coords = df[["lat", "lon"]].values
tree = cKDTree(coords)
dists, _ = tree.query(coords, k=2)
nn_dists = dists[:, 1] * 111  # rough km conversion
axes[2].hist(nn_dists, bins=40, color="#9b59b6", edgecolor="white", alpha=0.85, density=True)
axes[2].axvline(nn_dists.mean(), color="red", linestyle="--", linewidth=2,
                label=f"Mean: {nn_dists.mean():.3f} km")
axes[2].set_xlabel("Nearest-Neighbour Distance (km)")
axes[2].set_ylabel("Density")
axes[2].set_title("Nearest-Neighbour Distance\nDistribution", fontsize=11, fontweight="bold")
axes[2].legend(fontsize=9)

plt.tight_layout()
plt.savefig("outputs/02_hotspot_analysis.png", dpi=150, bbox_inches="tight")
plt.close()
print("[PLOT]  outputs/02_hotspot_analysis.png")

# ---- Folium interactive map -------------------------------------------
try:
    import folium
    from folium.plugins import HeatMap
    m = folium.Map(location=[52.3676, 4.9041], zoom_start=12, tiles="CartoDB positron")
    heat_data = df[["lat", "lon", "value"]].values.tolist()
    HeatMap(heat_data, radius=15, blur=10, max_zoom=13).add_to(m)
    for hood, grp in df.groupby("neighbourhood"):
        centroid_lat = grp["lat"].mean()
        centroid_lon = grp["lon"].mean()
        folium.Marker(
            [centroid_lat, centroid_lon],
            popup=f"<b>{hood}</b><br>Points: {len(grp)}<br>Avg Value: {grp['value'].mean():.1f}",
            icon=folium.Icon(color="red" if hood == "Centrum" else "blue"),
        ).add_to(m)
    m.save("outputs/geospatial_map.html")
    print("[MAP]   outputs/geospatial_map.html")
except ImportError:
    print("[MAP]   folium not installed — skipping interactive map")

print("\n[DONE]  Geospatial analysis complete.")
print(f"        {len(df):,} points | {df['neighbourhood'].nunique()} neighbourhoods | "
      f"Hotspot detection via Z-score")

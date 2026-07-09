# Geospatial Pattern Analysis & Interactive Mapping
[![Python](https://img.shields.io/badge/Python-3.8+-green)](https://python.org)
[![SQL](https://img.shields.io/badge/SQL-PostGIS-blue)](https://postgis.net/)
[![Folium](https://img.shields.io/badge/Map-Folium%20Interactive-orange)](https://python-visualization.github.io/folium/)
[![Tableau](https://img.shields.io/badge/Dashboard-Tableau%20Public-red)](https://public.tableau.com/app/profile/mac0173/vizzes)

## Business Problem

> *Tabular data cannot reveal where clusters form, which areas are underserved, or how geography correlates with outcomes. Spatial analysis answers these questions directly.*

This project demonstrates end-to-end geospatial analytics: point-in-polygon joins, nearest-neighbour distance modelling, hotspot detection via Z-score classification, and density mapping — all translatable to real-world use cases like retail site selection, urban planning, or logistics network analysis.

## Key Outputs

*Both charts and the map below are generated from synthetic demo point clusters (as noted in
the pipeline table) — this repo demonstrates geospatial techniques, it does not analyse a
real-world dataset.*

![Spatial Distribution Analysis](outputs/01_spatial_distribution.png)

![Hotspot Detection](outputs/02_hotspot_analysis.png)

**Interactive Folium map:** [`outputs/geospatial_map.html`](outputs/geospatial_map.html) — open in any browser.

**Tableau Dashboard:** [View on Tableau Public →](https://public.tableau.com/app/profile/mac0173/vizzes)

## Analytical Pipeline

| Stage | Method | Tool |
|-------|--------|------|
| Point data generation | Synthetic location clusters | NumPy, Pandas |
| Spatial distribution | Scatter + hexbin density map | Matplotlib |
| Hotspot detection | Z-score threshold classification | SciPy, SQL |
| Nearest-neighbour distance | `cKDTree` spatial index | SciPy |
| Interactive heatmap | HeatMap overlay + markers | Folium |
| PostGIS queries | Spatial joins, density, buffer analysis | PostGIS SQL |

## SQL Queries

See [`sql/geospatial_queries.sql`](sql/geospatial_queries.sql):

| Query | Technique | Use Case |
|-------|-----------|---------|
| Point-in-polygon density | `ST_Within` | Features per neighbourhood |
| Nearest-neighbour distance | `CROSS JOIN LATERAL` | Service coverage gaps |
| Spatial clustering | `ST_DWithin` + grouping | Cluster identification |
| Hotspot Z-score | Window function Z-score | Statistical significance |
| Buffer analysis | `ST_Buffer + ST_Intersects` | Catchment area impact |

## Quickstart

```bash
git clone https://github.com/Shreya-Macherla/Geospatial-Analysis
cd Geospatial-Analysis
pip install -r requirements.txt
python geospatial_analysis.py      # generates charts + interactive map
jupyter notebook Geospatial1.ipynb # original analysis notebooks
```

## Repository Structure

```
Geospatial-Analysis/
├── geospatial_analysis.py        # Standalone analysis + output generation
├── Geospatial1.ipynb             # Spatial data loading, joins, EDA
├── Geospatial2.ipynb             # Mapping, visualisation, dashboard prep
├── sql/
│   └── geospatial_queries.sql    # 5 PostGIS spatial queries
├── outputs/
│   ├── 01_spatial_distribution.png
│   ├── 02_hotspot_analysis.png
│   └── geospatial_map.html       # Interactive Folium heatmap
├── requirements.txt
└── README.md
```

## Tools

`Python 3.8` `GeoPandas` `Folium` `Shapely` `SciPy` `Pandas` `Matplotlib` `SQL (PostGIS)` `Tableau`

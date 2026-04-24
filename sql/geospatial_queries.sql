-- ============================================================
-- Geospatial Analytics — SQL Queries
-- Designed for PostGIS / PostgreSQL with spatial extensions
-- ============================================================

-- 1. Point-in-polygon: count locations within each district
SELECT
    d.district_name,
    COUNT(p.location_id)    AS location_count,
    d.area_km2,
    ROUND(COUNT(p.location_id) / d.area_km2, 2) AS density_per_km2
FROM districts d
LEFT JOIN points_of_interest p
    ON ST_Within(p.geom, d.geom)
GROUP BY d.district_name, d.area_km2
ORDER BY density_per_km2 DESC;

-- 2. Nearest neighbour distance between locations
SELECT
    a.location_id,
    a.location_name,
    b.location_id           AS nearest_id,
    b.location_name         AS nearest_name,
    ROUND(ST_Distance(
        ST_Transform(a.geom, 28992),
        ST_Transform(b.geom, 28992)
    )::numeric, 1)          AS distance_metres
FROM locations a
CROSS JOIN LATERAL (
    SELECT location_id, location_name, geom
    FROM locations
    WHERE location_id <> a.location_id
    ORDER BY a.geom <-> geom
    LIMIT 1
) b;

-- 3. Spatial clustering summary by region
SELECT
    region,
    COUNT(*)                                    AS total_points,
    ROUND(AVG(value_metric), 2)                 AS avg_value,
    ST_AsText(ST_Centroid(ST_Collect(geom)))     AS cluster_centroid
FROM spatial_data
GROUP BY region
ORDER BY total_points DESC;

-- 4. Hotspot identification using Z-score classification
WITH density_stats AS (
    SELECT
        district_name,
        density_per_km2,
        AVG(density_per_km2) OVER ()    AS avg_density,
        STDDEV(density_per_km2) OVER () AS std_density
    FROM district_density_view
)
SELECT
    district_name,
    density_per_km2,
    ROUND((density_per_km2 - avg_density) / NULLIF(std_density, 0), 2) AS z_score,
    CASE
        WHEN density_per_km2 > avg_density + std_density THEN 'Hotspot'
        WHEN density_per_km2 < avg_density - std_density THEN 'Cold spot'
        ELSE 'Average'
    END AS classification
FROM density_stats
ORDER BY z_score DESC;

-- 5. Buffer analysis: count features within radius
SELECT
    p.location_name,
    COUNT(n.feature_id) AS nearby_features,
    ST_AsText(ST_Buffer(p.geom::geography, 500)::geometry) AS buffer_500m
FROM primary_locations p
LEFT JOIN nearby_features n
    ON ST_DWithin(p.geom::geography, n.geom::geography, 500)
GROUP BY p.location_name, p.geom
ORDER BY nearby_features DESC;

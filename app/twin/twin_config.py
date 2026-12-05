# Outages that are still on the map. Restored
# ones are history and are asked for explicitly.
CURRENT_STATES = ("published", "active", "overdue")

# Outages that leave people without heating now;
# the affected people are counted from these.
HEATLESS_STATES = ("active", "overdue")

# Tolerance in degrees (about 20 m) for simplifying
# the district boundaries sent to the map.
DISTRICT_SIMPLIFY = 0.0002

# Decimal places of the GeoJSON coordinates,
# about 10 cm, more than the sources have.
GEOJSON_PRECISION = 6

# Outages in the given states as a GeoJSON feature
# collection, newest first; every column of the
# view except the geometry is a property.
OUTAGES_QUERY = """
    SELECT jsonb_build_object(
        'type', 'FeatureCollection',
        'features', COALESCE(jsonb_agg(jsonb_build_object(
            'type', 'Feature',
            'id', s.id,
            'geometry', ST_AsGeoJSON(s.geom, :precision)::jsonb,
            'properties', to_jsonb(s) - 'geom'
        ) ORDER BY s.starts_at DESC), '[]'::jsonb)
    )::text
    FROM outage_status s
    WHERE s.state = ANY(:states) AND s.geom IS NOT NULL
"""

# Addresses inside a heatless outage, counted once
# even when outage zones overlap. The join starts
# from the few outages, so it uses the spatial
# index of the addresses.
AFFECTED_ADDRESSES = """
    SELECT a.*
    FROM addresses a
    WHERE a.id IN (
        SELECT inside.id
        FROM outage_status s
        JOIN addresses inside ON ST_Contains(s.geom, inside.geom)
        WHERE s.state = ANY(:heatless_states)
    )
"""

# Estimated residents on district heating of one
# address, the share of its heated dwellings.
HEATED_RESIDENTS = (
    "a.residents * COALESCE(a.heated_dwellings, 0)::float / NULLIF(a.dwellings, 0)"
)

# Districts with their population and the people
# without heating now, as a GeoJSON collection.
DISTRICTS_QUERY = f"""
    WITH affected AS (
        SELECT
            a.district_code,
            count(*) AS buildings,
            round(sum({HEATED_RESIDENTS}))::int AS heated_residents
        FROM ({AFFECTED_ADDRESSES}) a
        GROUP BY a.district_code
    ),
    population AS (
        SELECT
            a.district_code,
            sum(a.residents) AS residents,
            round(sum({HEATED_RESIDENTS}))::int AS heated_residents
        FROM addresses a
        GROUP BY a.district_code
    )
    SELECT jsonb_build_object(
        'type', 'FeatureCollection',
        'features', jsonb_agg(jsonb_build_object(
            'type', 'Feature',
            'id', d.code,
            'geometry', ST_AsGeoJSON(
                ST_SimplifyPreserveTopology(d.geom, :tolerance), :precision
            )::jsonb,
            'properties', jsonb_build_object(
                'code', d.code,
                'name', d.name,
                'residents', COALESCE(p.residents, 0),
                'heated_residents', COALESCE(p.heated_residents, 0),
                'affected_buildings', COALESCE(f.buildings, 0),
                'affected_residents', COALESCE(f.heated_residents, 0)
            )
        ) ORDER BY d.code)
    )::text
    FROM districts d
    LEFT JOIN affected f ON f.district_code = d.code
    LEFT JOIN population p ON p.district_code = d.code
"""

# Pipes of the network as a GeoJSON collection.
NETWORK_QUERY = """
    SELECT jsonb_build_object(
        'type', 'FeatureCollection',
        'features', COALESCE(jsonb_agg(jsonb_build_object(
            'type', 'Feature',
            'id', n.id,
            'geometry', ST_AsGeoJSON(n.geom, :precision)::jsonb,
            'properties', jsonb_build_object('kind', n.kind, 'length_m', n.length_m)
        )), '[]'::jsonb)
    )::text
    FROM network_segments n
"""

# Headline figures of the twin in one row: the
# freshness of the data (K5), outages by state
# and kind, the people without heating now and
# the weather at this hour and for the next day.
SUMMARY_QUERY = f"""
    WITH affected AS ({AFFECTED_ADDRESSES})
    SELECT
        (SELECT max(last_seen_at) FROM outages) AS last_poll_at,
        (
            SELECT COALESCE(jsonb_object_agg(state, n), '{{}}'::jsonb)
            FROM (SELECT state, count(*) AS n FROM outage_status GROUP BY state) x
        ) AS by_state,
        (
            SELECT COALESCE(jsonb_object_agg(kind, n), '{{}}'::jsonb)
            FROM (
                SELECT kind, count(*) AS n FROM outage_status
                WHERE state = ANY(:current_states) GROUP BY kind
            ) x
        ) AS by_kind,
        (SELECT count(*) FROM affected) AS affected_buildings,
        (SELECT COALESCE(sum(residents), 0) FROM affected) AS affected_residents,
        (
            SELECT COALESCE(round(sum({HEATED_RESIDENTS})), 0)::int FROM affected a
        ) AS affected_heated_residents,
        (
            SELECT temperature_c FROM weather_hours
            WHERE hour = date_trunc('hour', now())
        ) AS temperature_now_c,
        (
            SELECT min(temperature_c) FROM weather_hours
            WHERE hour > now() AND hour <= now() + interval '24 hours'
        ) AS temperature_min_24h_c
"""

# Risk cells with their latest score and factors
# as a GeoJSON collection, riskiest first.
RISK_QUERY = """
    SELECT jsonb_build_object(
        'type', 'FeatureCollection',
        'features', COALESCE(jsonb_agg(jsonb_build_object(
            'type', 'Feature',
            'id', c.id,
            'geometry', ST_AsGeoJSON(c.geom, :precision)::jsonb,
            'properties', jsonb_build_object(
                'id', c.id,
                'district', d.name,
                'percentile', r.percentile,
                'top', r.top,
                'scored_at', r.scored_at,
                'factors', r.factors,
                'features', r.features
            )
        ) ORDER BY r.score DESC), '[]'::jsonb)
    )::text
    FROM risk_cells c
    JOIN risk_scores r ON r.cell_id = c.id
    LEFT JOIN LATERAL (
        SELECT name FROM districts
        WHERE ST_Contains(geom, ST_PointOnSurface(c.geom)) LIMIT 1
    ) d ON true
"""

# Latest training run of every model.
MODELS_QUERY = """
    SELECT DISTINCT ON (model) model, trained_at, metrics
    FROM model_runs
    ORDER BY model, trained_at DESC
"""

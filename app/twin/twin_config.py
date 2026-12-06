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

# Days of history replayed on the map by default,
# and the most the timeline can ask for.
TIMELINE_DAYS = 7
TIMELINE_MAX_DAYS = 30

# Outages that left people without heating in the
# days before the last poll, for the replay on the
# map. A current outage lasts until the last poll
# (ends_at is null), a restored one until it left
# the site, or its last sighting when that is not
# known. The window is in the collection, so the
# replay follows the data, not the clock.
TIMELINE_QUERY = """
    WITH last_poll AS (SELECT max(last_seen_at) AS at FROM outages),
    spans AS (
        SELECT s.id, s.kind, COALESCE(s.name, s.region) AS name,
            s.heated_residents, s.geom,
            COALESCE(s.starts_at, s.first_seen_at) AS starts_at,
            CASE WHEN s.state = 'restored'
                THEN COALESCE(s.restored_at, s.last_seen_at) END AS ends_at
        FROM outage_status s
        WHERE s.state <> 'published' AND s.geom IS NOT NULL
    )
    SELECT jsonb_build_object(
        'type', 'FeatureCollection',
        'from', last_poll.at - make_interval(days => :days),
        'to', last_poll.at,
        'features', COALESCE(jsonb_agg(jsonb_build_object(
            'type', 'Feature',
            'id', spans.id,
            'geometry', ST_AsGeoJSON(spans.geom, :precision)::jsonb,
            'properties', to_jsonb(spans) - 'geom'
        ) ORDER BY spans.starts_at) FILTER (WHERE spans.id IS NOT NULL), '[]'::jsonb)
    )::text
    FROM last_poll
    LEFT JOIN spans ON spans.starts_at < last_poll.at
        AND COALESCE(spans.ends_at, last_poll.at)
            > last_poll.at - make_interval(days => :days)
    GROUP BY last_poll.at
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
        'features', COALESCE(jsonb_agg(jsonb_build_object(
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
        ) ORDER BY d.code), '[]'::jsonb)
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

# Outages in the given states as plain rows for
# the CSV export, without the geometry.
OUTAGE_ROWS_QUERY = """
    SELECT
        s.id, s.kind, s.state, s.region, s.name, s.starts_at, s.expected_until,
        s.predicted_until, s.restored_at, s.buildings, s.residents,
        s.heated_residents, s.addresses
    FROM outage_status s
    WHERE s.state = ANY(:states)
    ORDER BY s.starts_at DESC NULLS LAST
"""

# Words of an address that only say what kind of
# place it is, so a search ignores them.
ADDRESS_STOP_WORDS = frozenset({
    "УЛ", "УЛИЦА", "БУЛ", "БУЛЕВАРД", "Ж", "К", "ЖК", "КВ", "ПЛ", "БЛ", "БЛОК",
    "NO", "НО", "ГР", "СОФИЯ"
})

# Addresses found by a search.
ADDRESSES_SHOWN = 10

# Census addresses matched by the search, exact
# numbers and buildings on district heating first,
# with the outages on the map that cover them and
# the risk of their cell. The conditions are added by the
# search from fixed templates.
ADDRESSES_QUERY = """
    WITH found AS (
        SELECT a.*, ({number_match}) AS exact
        FROM addresses a
        WHERE ({number_match}) OR ({street_match})
        ORDER BY
            exact DESC, COALESCE(a.heated_dwellings, 0) > 0 DESC, a.street,
            length(a.number), a.number
        LIMIT :limit
    )
    SELECT
        f.id, f.street, f.number, d.name AS district, f.residents,
        round(
            f.residents * COALESCE(f.heated_dwellings, 0)::float
            / NULLIF(f.dwellings, 0)
        )::int AS heated_residents,
        f.built_year,
        ST_X(f.geom) AS longitude, ST_Y(f.geom) AS latitude,
        COALESCE((
            SELECT jsonb_agg(jsonb_build_object(
                'id', s.id, 'kind', s.kind, 'state', s.state,
                'starts_at', s.starts_at, 'expected_until', s.expected_until,
                'predicted_until', s.predicted_until
            ) ORDER BY s.starts_at)
            FROM outage_status s
            WHERE s.state = ANY(:states) AND ST_Contains(s.geom, f.geom)
        ), '[]'::jsonb) AS outages,
        (
            SELECT r.percentile FROM risk_cells c
            JOIN risk_scores r ON r.cell_id = c.id
            WHERE ST_Contains(c.geom, f.geom) LIMIT 1
        ) AS risk_percentile
    FROM found f
    LEFT JOIN districts d ON d.code = f.district_code
    ORDER BY
        f.exact DESC, COALESCE(f.heated_dwellings, 0) > 0 DESC, f.street,
        length(f.number), f.number
"""

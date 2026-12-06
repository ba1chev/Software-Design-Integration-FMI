# Pieces shorter than this are not a practical
# replacement job; they still count towards the
# pipe length of their cell.
MIN_PIECE_M = 100

# An accident this close to a trunk pipe is
# taken to come from it. The share of such
# accidents is the most that replacing all trunk
# pipe in a cell can remove from its risk.
TRUNK_DISTANCE_M = 100

# Window of recent accidents that sets the level
# of the rates. The archive misses many short
# accidents, so the risk model gives only the
# spatial pattern; the level comes from the
# newest data and improves as the live history
# grows.
CALIBRATION_DAYS = 90

# Horizon of the recommendations: a replacement
# pays off over years, so its benefit is shown
# per year.
PLAN_HORIZON_DAYS = 365

# Assumed rise of the accident rate per degree of
# daily mean temperature below COLD_NORMAL. The
# archive is too sparse to estimate it (the
# correlation was 0.05), so it is an explicit
# assumption until the live data of January can
# calibrate it.
COLD_EFFECT = 0.05
COLD_NORMAL = 0.0

# Monte Carlo runs of a scenario and their seed,
# so the same scenario gives the same answer.
SIMULATIONS = 2000
SEED = 22

# Quantiles of the band shown around the mean.
LOW_QUANTILE = 0.1
HIGH_QUANTILE = 0.9

# Budgets of the K1 backtest in kilometres.
BACKTEST_BUDGETS_KM = (5, 10, 20)

# The knapsack solver needs integer values.
VALUE_SCALE = 100

# Cuts every existing segment at the cell borders
# of the risk grid; planned pipes do not exist yet.
PIECES_QUERY = """
    INSERT INTO plan_pieces (id, segment_id, cell_id, kind, length_m, geom)
    SELECT
        n.id || ':' || c.id, n.id, c.id, n.kind,
        ST_Length(ST_Transform(p.geom, :srid)),
        ST_Multi(p.geom)
    FROM network_segments n
    JOIN risk_cells c ON ST_Intersects(n.geom, c.geom)
    CROSS JOIN LATERAL (
        SELECT ST_CollectionExtract(ST_Intersection(n.geom, c.geom), 2) AS geom
    ) p
    WHERE n.kind <> 'planned' AND NOT ST_IsEmpty(p.geom)
"""

# Every scored cell with its accident probability
# for the next quarter, its people on district
# heating, its building age and its pipe length.
CELLS_QUERY = """
    WITH people AS (
        SELECT
            floor(ST_X(p) / :size)::int AS i, floor(ST_Y(p) / :size)::int AS j,
            sum(
                residents * COALESCE(heated_dwellings, 0)::float
                / NULLIF(dwellings, 0)
            ) AS heated_residents
        FROM (SELECT ST_Transform(geom, :srid) AS p, * FROM addresses) a
        GROUP BY 1, 2
    ),
    pipes AS (
        SELECT cell_id, sum(length_m) AS trunk_m
        FROM plan_pieces GROUP BY cell_id
    )
    SELECT
        c.id, c."column" AS i, c."row" AS j,
        d.name AS district,
        r.score AS probability,
        r.percentile,
        r.factors,
        (r.features ->> 'built_year')::float AS built_year,
        COALESCE(people.heated_residents, 0) AS heated_residents,
        COALESCE(pipes.trunk_m, 0) AS trunk_m
    FROM risk_cells c
    JOIN risk_scores r ON r.cell_id = c.id
    LEFT JOIN people ON people.i = c."column" AND people.j = c."row"
    LEFT JOIN pipes ON pipes.cell_id = c.id
    LEFT JOIN LATERAL (
        SELECT name FROM districts
        WHERE ST_Contains(geom, ST_PointOnSurface(c.geom)) LIMIT 1
    ) d ON true
"""

# Replacement units with their map geometry.
PIECES_SELECT = """
    SELECT
        id, segment_id, cell_id, kind, length_m,
        ST_AsGeoJSON(geom, 6) AS geometry
    FROM plan_pieces
    WHERE length_m >= :min_length
"""

# Accidents with what they cost: people without
# heating and the published duration in hours.
ACCIDENTS_QUERY = """
    SELECT
        COALESCE(starts_at, published_at, first_seen_at) AS started_at,
        floor(ST_X(p) / :size)::int AS i,
        floor(ST_Y(p) / :size)::int AS j,
        heated_residents,
        CASE WHEN expected_until > COALESCE(starts_at, first_seen_at)
            THEN extract(epoch FROM
                expected_until - COALESCE(starts_at, first_seen_at)
            ) / 3600
        END AS hours,
        ST_DWithin(p, (
            SELECT ST_Transform(ST_Collect(geom), :srid)
            FROM network_segments WHERE kind <> 'planned'
        ), :trunk_distance) AS near_trunk
    FROM (
        SELECT *, ST_Transform(ST_PointOnSurface(geom), :srid) AS p
        FROM outage_status
        WHERE kind = 'accident' AND geom IS NOT NULL
    ) o
"""

# Repair windows (ФИ9): a planned repair cuts the
# heating, so it should fall on the mildest working
# hours of the coming days. The need for heat is
# counted in degree-hours below the base of 18 °C,
# and above a daily mean of 12 °C the heating is
# not on at all (the end of the heating season).
HEATING_BASE_C = 18.0
HEATING_LIMIT_C = 12.0
WORK_START_HOUR = 8
WORK_END_HOUR = 18
WINDOW_DAYS = 7

# Local calendar of the working hours, of the
# forecast days and of the accident counts.
TIMEZONE = "Europe/Sofia"
WINDOWS_SHOWN = 5

# Hourly temperature forecast from now on.
FORECAST_HOURS_QUERY = """
    SELECT hour, temperature_c
    FROM weather_hours
    WHERE hour >= date_trunc('hour', now())
        AND hour < now() + make_interval(days => :days)
        AND temperature_c IS NOT NULL
    ORDER BY hour
"""

# Planned repairs on the map, in one district when
# a name is given: a window on top of one cuts the
# heating twice or needs crews that are busy.
DISTRICT_OUTAGES_QUERY = """
    SELECT
        s.id, s.kind,
        COALESCE(s.starts_at, s.first_seen_at) AS starts_at,
        s.expected_until
    FROM outage_status s
    WHERE s.state = ANY(:states) AND s.geom IS NOT NULL AND s.kind = 'repairs'
        AND (CAST(:district AS text) IS NULL OR EXISTS (
            SELECT 1 FROM districts d
            WHERE d.name = :district AND ST_Intersects(d.geom, s.geom)
        ))
"""

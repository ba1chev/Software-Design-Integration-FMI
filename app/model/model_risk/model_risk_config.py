# Side of a risk cell in metres.
CELL_SIZE = 500

# UTM zone 34N, a metric system for Sofia, in which
# the grid is laid out and lengths are measured.
METRIC_SRID = 32634

# Length of one training period in months. Short
# periods would hold too few observed accidents,
# because the archive saw only a few per month.
PERIOD_MONTHS = 3

# First period of the training panel; the archive
# has almost no records before it.
HISTORY_START = "2022-01-01"

# Start of the held-out window of the K3 evaluation:
# the model is trained on what came before only.
EVALUATION_CUTOFF = "2026-09-01"

# Half-life in days of the weight of a past outage
# in the history features.
HALF_LIFE_DAYS = 365

# Days since the last accident of a cell that
# never had one, so the feature stays finite.
NEVER_DAYS = 3650

# Share of cells counted as the riskiest (K3).
TOP_SHARE = 0.2

# Number of factors stored to explain a score.
TOP_FACTORS = 3

# Features of the model. The census and network
# features (STATIC_FEATURES) were tried on two
# validation windows before the cutoff and made
# K3 worse: accidents recur where they happened,
# so the model uses the history of a cell only.
FEATURES = (
    "accidents_decayed",
    "neighbour_accidents_decayed",
    "repairs_decayed",
    "days_since_accident"
)

# Kept with every score to describe the cell on
# the map, but not used by the model.
STATIC_FEATURES = (
    "heated_dwellings",
    "residents",
    "buildings",
    "built_year",
    "heated_before_1970",
    "hot_water_m",
    "steam_m",
    "trunk_distance_m"
)

# Monotone constraints: more and more recent
# history means more risk, which keeps the model
# and its explanations plausible.
MONOTONE = {
    "accidents_decayed": 1,
    "neighbour_accidents_decayed": 1,
    "days_since_accident": -1
}

# Small trees and strong regularisation for a
# panel with a few hundred positive cells.
PARAMS = {
    "objective": "binary",
    "learning_rate": 0.03,
    "num_leaves": 7,
    "min_data_in_leaf": 30,
    "feature_fraction": 0.8,
    "bagging_fraction": 0.8,
    "bagging_freq": 1,
    "lambda_l2": 5.0,
    "verbose": -1,
    "seed": 22
}
ROUNDS = 300

# Cells of the metric grid that hold at least one
# dwelling on district heating.
GRID_QUERY = """
    INSERT INTO risk_cells (id, "column", "row", geom)
    SELECT
        c.i || '_' || c.j, c.i, c.j,
        ST_Transform(ST_MakeEnvelope(
            c.i * :size, c.j * :size, (c.i + 1) * :size, (c.j + 1) * :size, :srid
        ), 4326)
    FROM (
        SELECT DISTINCT
            floor(ST_X(p) / :size)::int AS i, floor(ST_Y(p) / :size)::int AS j
        FROM (
            SELECT ST_Transform(geom, :srid) AS p
            FROM addresses WHERE heated_dwellings > 0
        ) served
    ) c
    ON CONFLICT (id) DO NOTHING
"""

# Static features of every cell: its buildings
# and people from the census and the trunk pipes
# from the master plan. The building year is the
# mean over dwellings on district heating.
STATIC_QUERY = """
    WITH located AS (
        SELECT
            floor(ST_X(p) / :size)::int AS i, floor(ST_Y(p) / :size)::int AS j,
            residents, dwellings, heated_dwellings, built_year
        FROM (SELECT ST_Transform(geom, :srid) AS p, * FROM addresses) a
    ),
    stats AS (
        SELECT
            i, j,
            count(*) AS buildings,
            COALESCE(sum(residents), 0) AS residents,
            COALESCE(sum(heated_dwellings), 0) AS heated_dwellings,
            sum(built_year * heated_dwellings)::float
                / NULLIF(sum(heated_dwellings) FILTER (WHERE built_year IS NOT NULL), 0)
                AS built_year,
            COALESCE(sum(heated_dwellings) FILTER (WHERE built_year < 1970), 0)::float
                / NULLIF(sum(heated_dwellings), 0) AS heated_before_1970
        FROM located
        GROUP BY i, j
    ),
    pipes AS (
        SELECT
            c.id,
            sum(ST_Length(ST_Intersection(
                ST_Transform(n.geom, :srid), ST_Transform(c.geom, :srid)
            ))) FILTER (WHERE n.kind = 'hot_water') AS hot_water_m,
            sum(ST_Length(ST_Intersection(
                ST_Transform(n.geom, :srid), ST_Transform(c.geom, :srid)
            ))) FILTER (WHERE n.kind = 'steam') AS steam_m
        FROM risk_cells c
        JOIN network_segments n ON ST_Intersects(n.geom, c.geom)
        GROUP BY c.id
    )
    SELECT
        c.id, c."column" AS i, c."row" AS j,
        COALESCE(s.heated_dwellings, 0) AS heated_dwellings,
        COALESCE(s.residents, 0) AS residents,
        COALESCE(s.buildings, 0) AS buildings,
        s.built_year,
        s.heated_before_1970,
        COALESCE(p.hot_water_m, 0) AS hot_water_m,
        COALESCE(p.steam_m, 0) AS steam_m,
        (
            SELECT min(ST_Distance(
                ST_Transform(n.geom, :srid), ST_Transform(ST_Centroid(c.geom), :srid)
            ))
            FROM network_segments n WHERE n.kind <> 'planned'
        ) AS trunk_distance_m
    FROM risk_cells c
    LEFT JOIN stats s ON s.i = c."column" AND s.j = c."row"
    LEFT JOIN pipes p ON p.id = c.id
"""

# Accidents and repairs with the grid cell of a
# point inside their zone and their start time.
OUTAGES_QUERY = """
    SELECT
        o.kind,
        COALESCE(o.starts_at, o.published_at, o.first_seen_at) AS started_at,
        floor(ST_X(o.p) / :size)::int AS i,
        floor(ST_Y(o.p) / :size)::int AS j
    FROM (
        SELECT *, ST_Transform(ST_PointOnSurface(geom), :srid) AS p
        FROM outages
        WHERE geom IS NOT NULL AND kind IN ('accident', 'repairs')
    ) o
"""

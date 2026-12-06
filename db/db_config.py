# Run before the tables are created, so that
# the geometry columns have their types.
POSTGIS_SETUP = "CREATE EXTENSION IF NOT EXISTS postgis"

# Every connection is checked before it is used,
# because the container may have been restarted.
POOL_PRE_PING = True

# Columns added after the first release: create_all
# creates missing tables but never alters one.
SCHEMA_UPDATES = (
    "ALTER TABLE outages ADD COLUMN IF NOT EXISTS gone_at timestamptz",
)

# Views of the twin, recreated on every start so
# that a changed definition is always applied.
VIEWS_SETUP = (
    # Dropped first, because CREATE OR REPLACE
    # cannot change the columns of a view.
    "DROP VIEW IF EXISTS outage_status",
    # Current state and affected people of every
    # outage. The last poll is the newest sighting:
    # a record missing from it has been removed,
    # which means the heating is back. Residents on
    # district heating are estimated from the share
    # of heated dwellings; a missing census count of
    # heated dwellings means none. The predicted
    # restoration (K2) scales the announced duration
    # by the latest ratio of the restoration model
    # for the kind; restored outages need none.
    """
        CREATE VIEW outage_status AS
        WITH last_poll AS (SELECT max(last_seen_at) AS at FROM outages),
        restoration AS (
            SELECT metrics -> 'ratios' AS ratios
            FROM model_runs WHERE model = 'restoration'
            ORDER BY trained_at DESC LIMIT 1
        )
        SELECT
            o.id, o.kind, o.name, o.region, o.addresses, o.starts_at,
            o.expected_until, o.published_at, o.first_seen_at, o.last_seen_at,
            CASE WHEN o.last_seen_at < last_poll.at THEN o.gone_at END AS restored_at,
            CASE
                WHEN o.last_seen_at < last_poll.at THEN NULL
                WHEN o.expected_until > COALESCE(o.starts_at, o.first_seen_at)
                THEN COALESCE(o.starts_at, o.first_seen_at)
                    + (o.expected_until - COALESCE(o.starts_at, o.first_seen_at))
                    * (restoration.ratios ->> o.kind)::float
            END AS predicted_until,
            CASE
                WHEN o.last_seen_at < last_poll.at THEN 'restored'
                WHEN o.starts_at > now() THEN 'published'
                WHEN o.expected_until < now() THEN 'overdue'
                ELSE 'active'
            END AS state,
            COALESCE(people.buildings, 0) AS buildings,
            COALESCE(people.residents, 0) AS residents,
            COALESCE(round(people.heated_residents), 0)::int AS heated_residents,
            o.geom
        FROM outages o
        CROSS JOIN last_poll
        LEFT JOIN restoration ON true
        LEFT JOIN LATERAL (
            SELECT
                count(*) AS buildings,
                sum(a.residents) AS residents,
                sum(
                    a.residents * COALESCE(a.heated_dwellings, 0)::float
                    / NULLIF(a.dwellings, 0)
                ) AS heated_residents
            FROM addresses a
            WHERE ST_Contains(o.geom, a.geom)
        ) people ON true
    """
)

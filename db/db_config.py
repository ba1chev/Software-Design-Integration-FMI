# Run before the tables are created, so that
# the geometry columns have their types.
POSTGIS_SETUP = "CREATE EXTENSION IF NOT EXISTS postgis"

# Every connection is checked before it is used,
# because the container may have been restarted.
POOL_PRE_PING = True

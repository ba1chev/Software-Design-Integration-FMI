# Days ahead of the accident forecast (K4).
HORIZON_DAYS = 7

# First origin of the K4 backtest, the same held-out
# window as the K3 evaluation of the risk model.
BACKTEST_START = "2026-09-01"

# Start time of every accident, as the risk and
# the planning model count them.
ACCIDENTS_QUERY = """
    SELECT COALESCE(starts_at, published_at, first_seen_at) AS started_at
    FROM outages
    WHERE kind = 'accident'
"""

# Daily mean temperature of every Sofia day with
# weather data, observed or forecast.
TEMPERATURES_QUERY = """
    SELECT
        (hour AT TIME ZONE :timezone)::date AS day,
        avg(temperature_c) AS temperature_c
    FROM weather_hours
    WHERE temperature_c IS NOT NULL
    GROUP BY 1
    ORDER BY 1
"""

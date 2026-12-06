# The restoration time of an outage is known only
# when the first poll without it came soon after
# its last sighting; then the midpoint is within
# this many hours of the true moment.
PRECISE_GAP_HOURS = 1

# Weight of the prior ratio 1 (the announced time)
# in outages: a kind with few restored outages
# keeps close to the announcement, and the ratio
# moves to the data as they accumulate.
PRIOR_OUTAGES = 10

# Shortest actual duration in hours, so that an
# outage closed at once does not dominate the
# mean of the log ratios.
MIN_HOURS = 0.25

# Restored outages needed before K2 is reported;
# with fewer the error of the error is too large.
MIN_EVALUATED = 30

# Restored outages with a known restoration time,
# their announced and their actual duration.
OUTAGES_QUERY = """
    SELECT
        kind,
        started_at,
        last_seen_at + (gone_at - last_seen_at) / 2 AS restored_at,
        extract(epoch FROM expected_until - started_at) / 3600 AS announced_hours,
        extract(epoch FROM
            last_seen_at + (gone_at - last_seen_at) / 2 - started_at
        ) / 3600 AS actual_hours
    FROM (
        SELECT *, COALESCE(starts_at, first_seen_at) AS started_at FROM outages
    ) o
    WHERE gone_at IS NOT NULL
        AND gone_at - last_seen_at <= make_interval(hours => :gap)
        AND expected_until > started_at
        AND last_seen_at > started_at
    ORDER BY restored_at
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class PlanImpact:
    """What a typical accident costs and how often accidents happen, measured on the
    accidents known at a given moment. Medians are used because a few huge zones and
    month-long published durations would otherwise dominate, and the share near trunk
    pipes caps what replacing them can achieve."""

    # Median people on district heating per zone.
    residents_per_accident: float
    # Median published duration in hours.
    hours_per_accident: float
    # Share of accidents near a trunk pipe.
    trunk_share: float
    # Accidents per day in the recent window.
    accidents_per_day: float

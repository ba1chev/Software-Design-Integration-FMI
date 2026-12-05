from sqlalchemy import Boolean, Column, DateTime, Float

from db.db_base import Base


class WeatherHour(Base):
    """Hourly weather in the centre of Sofia from Open-Meteo, the observed past and the
    forecast in one table. Every download overwrites the overlapping hours, so a
    forecast hour is replaced by its observed value once it has passed and the
    forecast for the next days stays fresh."""

    __tablename__ = "weather_hours"

    hour = Column(DateTime(timezone=True), primary_key=True)
    temperature_c = Column(Float, nullable=True)
    precipitation_mm = Column(Float, nullable=True)
    wind_speed_kmh = Column(Float, nullable=True)
    is_forecast = Column(Boolean, nullable=False, default=False)

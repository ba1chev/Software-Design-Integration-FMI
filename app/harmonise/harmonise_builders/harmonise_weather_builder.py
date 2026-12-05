from sqlalchemy.orm import Session

from app.harmonise import HarmoniseWriter
from app.harmonise.harmonise_weather import HarmoniseWeather


def build_weather_harmonise(session: Session) -> HarmoniseWeather:
    return HarmoniseWeather(HarmoniseWriter(session))

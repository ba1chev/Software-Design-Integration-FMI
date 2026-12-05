from sqlalchemy.orm import Session

from app.harmonise.harmonise_outages import HarmoniseOutages, HarmoniseOutagesTimeline
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseGeometry, HarmoniseWriter


def build_outages_harmonise(session: Session) -> HarmoniseOutages:
    return HarmoniseOutages(
        HarmoniseGeoJSONReader(), HarmoniseGeometry(), HarmoniseOutagesTimeline(),
        HarmoniseWriter(session)
    )

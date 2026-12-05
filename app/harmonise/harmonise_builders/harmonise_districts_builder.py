from sqlalchemy.orm import Session

from app.harmonise.harmonise_districts import HarmoniseDistricts
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseGeometry, HarmoniseWriter


def build_districts_harmonise(session: Session) -> HarmoniseDistricts:
    return HarmoniseDistricts(
        HarmoniseGeoJSONReader(), HarmoniseGeometry(), HarmoniseWriter(session)
    )

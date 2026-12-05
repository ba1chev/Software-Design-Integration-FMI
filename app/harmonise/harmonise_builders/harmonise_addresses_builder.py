from sqlalchemy.orm import Session

from app.harmonise.harmonise_addresses import HarmoniseAddresses
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseGeometry, HarmoniseWriter


def build_addresses_harmonise(session: Session) -> HarmoniseAddresses:
    return HarmoniseAddresses(
        HarmoniseGeoJSONReader(), HarmoniseGeometry(), HarmoniseWriter(session)
    )

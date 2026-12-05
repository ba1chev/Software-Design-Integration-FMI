from sqlalchemy.orm import Session

from app.harmonise.harmonise_network import HarmoniseNetwork
from app.harmonise import HarmoniseGeoJSONReader, HarmoniseGeometry, HarmoniseWriter


def build_network_harmonise(session: Session) -> HarmoniseNetwork:
    return HarmoniseNetwork(
        HarmoniseGeoJSONReader(), HarmoniseGeometry(), HarmoniseWriter(session)
    )

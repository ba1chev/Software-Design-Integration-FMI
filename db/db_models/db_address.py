from geoalchemy2 import Geometry
from sqlalchemy import Column, Integer, String

from db.db_base import Base
from db.db_models.db_models_config import SRID


class Address(Base):
    """Geocoded address of a residential building with its 2011 census figures, loaded
    from the Sofiaplan open data. The number of residents and of dwellings heated by
    district heating turn an outage polygon into affected people, and the building
    year is the age signal of the risk model."""

    __tablename__ = "addresses"

    # Source row id of the census dataset.
    id = Column(Integer, primary_key=True)
    building_id = Column(String(20), nullable=True, index=True)
    district_code = Column(String(2), nullable=True, index=True)
    street = Column(String(200), nullable=True)
    number = Column(String(20), nullable=True)
    residents = Column(Integer, nullable=True)
    dwellings = Column(Integer, nullable=True)
    # Dwellings heated by district heating.
    heated_dwellings = Column(Integer, nullable=True)
    built_year = Column(Integer, nullable=True)
    geom = Column(Geometry("POINT", srid=SRID), nullable=False)

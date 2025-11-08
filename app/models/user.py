from sqlalchemy import Column, Integer, String
from .base import Base
from geoalchemy2 import Geography
from sqlalchemy import func


class User(Base):
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    # optional user location for personalization
    location = Column(Geography(geometry_type='POINT', srid=4326), nullable=True)


@staticmethod
def point(lat: float, lon: float):
    return func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326)
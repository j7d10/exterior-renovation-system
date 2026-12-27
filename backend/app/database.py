from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from .utils import ROOT
db=create_engine(f"sqlite:///{ROOT/'renovation_v2.db'}")
class Base(DeclarativeBase): pass

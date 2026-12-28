from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from .utils import DATA
db=create_engine(f"sqlite:///{DATA/'renovation_v2.db'}")
class Base(DeclarativeBase): pass

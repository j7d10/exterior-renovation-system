from sqlalchemy import String,Text,Integer,Float,ForeignKey
from sqlalchemy.orm import Mapped,mapped_column
from ..database import Base
PK=lambda:mapped_column(String,primary_key=True)
FK=lambda:mapped_column(ForeignKey("projects.id"),primary_key=True)
class Project(Base):
    __tablename__="projects"
    id:Mapped[str]=PK(); data:Mapped[str]=mapped_column(Text)
class Region(Base):
    __tablename__="regions"
    project_id:Mapped[str]=FK(); id:Mapped[str]=PK()
    position:Mapped[int]=mapped_column(Integer); type:Mapped[str]=mapped_column(String)
    points:Mapped[str]=mapped_column(Text); measurement:Mapped[str]=mapped_column(Text)
class Assignment(Base):
    __tablename__="material_assignments"
    project_id:Mapped[str]=FK(); design:Mapped[str]=PK(); region_id:Mapped[str]=PK()
    material_id:Mapped[str]=mapped_column(ForeignKey("materials.id")); saved_rates:Mapped[str]=mapped_column(Text)
class Material(Base):
    __tablename__="materials"
    id:Mapped[str]=PK(); name:Mapped[str]=mapped_column(String); category:Mapped[str]=mapped_column(String)
    unit:Mapped[str]=mapped_column(String); coverage:Mapped[float]=mapped_column(Float)
    rate:Mapped[float]=mapped_column(Float); labour:Mapped[float]=mapped_column(Float)
    wastage:Mapped[float]=mapped_column(Float); extra:Mapped[str]=mapped_column(Text)
class Estimate(Base):
    __tablename__="estimates"
    id:Mapped[str]=PK(); project_id:Mapped[str]=mapped_column(String,index=True); data:Mapped[str]=mapped_column(Text)
class User(Base):
    __tablename__="users"
    id:Mapped[str]=PK(); salt:Mapped[str]=mapped_column(String); hash:Mapped[str]=mapped_column(String); token:Mapped[str]=mapped_column(String,index=True)

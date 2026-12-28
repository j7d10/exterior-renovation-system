from typing import Literal
from pydantic import BaseModel,ConfigDict,Field

class Region(BaseModel):
    id:str=Field(pattern=r"^R\d+$")
    type:Literal["Main Wall","Balcony","Pillar","Parapet Wall","Gate Area","Roof Edge","Railing","Window","Door"]
    points:list[tuple[float,float]]=Field(min_length=3)
    w:float=Field(0,ge=0); h:float=Field(0,ge=0); depth:float=Field(0,ge=0); extra:float=Field(0,ge=0)
    sides:int=Field(3,ge=1,le=4); confirmed:bool=False; source:str="Hand-drawn"
class Mat(BaseModel):
    model_config=ConfigDict(extra="allow")
    color:str=Field(pattern=r"^#[0-9a-fA-F]{6}$")
    rate:float=Field(ge=0); labour:float=Field(ge=0); wastage:float=Field(ge=0)
    coverage:float=Field(gt=0); coats:float=Field(gt=0); tile_w:float=Field(gt=0); tile_h:float=Field(gt=0)
class Ref(BaseModel):
    points:list[tuple[float,float]]=Field(min_length=2,max_length=2); feet:float=Field(gt=0)
class Plane(BaseModel):
    points:list[tuple[float,float]]=Field(min_length=4,max_length=4); width:float=Field(gt=0,le=1000); height:float=Field(gt=0,le=1000)
class Update(BaseModel):
    name:str|None=Field(None,pattern=r"\S",max_length=80); regions:list[Region]|None=None; designs:dict[str,dict[str,Mat]]|None=None
    active:str|None=None; reference:Ref|None=None; door_ft:float|None=Field(None,gt=0); plane:Plane|None=None; planes:list[Plane]|None=Field(None,max_length=8)
class Area(BaseModel):
    x0:int=Field(ge=0); y0:int=Field(ge=0); x1:int=Field(ge=0); y1:int=Field(ge=0)

class Blank(BaseModel): name:str=Field("My house",pattern=r"\S",max_length=80)

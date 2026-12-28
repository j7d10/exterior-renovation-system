import uuid
from typing import Literal
from fastapi import APIRouter,HTTPException
from pydantic import BaseModel,Field
from ..services import store
from ..utils import current
from .auth import is_admin
router=APIRouter()
class Material(BaseModel):
    name:str=Field(pattern=r"\S",max_length=60); category:str=Field(pattern=r"\S",max_length=40)
    unit:Literal["litre","sq ft","running ft"]; coverage:float=Field(gt=0); rate:float=Field(ge=0)
    labour:float=Field(ge=0); wastage:float=Field(ge=0,le=100); coats:float=Field(1,gt=0)
    tile_w:float=Field(2,gt=0); tile_h:float=Field(2,gt=0)
    color:str=Field(pattern=r"^#[0-9a-fA-F]{6}$"); description:str=Field("",max_length=300)
def guard():
    if not is_admin(current.get()): raise HTTPException(403,"Only the admin account can change the catalogue.")
@router.get("/api/materials")
def materials(): return store.materials()
@router.get("/api/materials/{mid}")
def material(mid:str):
    for m in store.materials():
        if m["id"]==mid: return m
    raise HTTPException(404,"Material not found")
@router.post("/api/materials")
def add(m:Material):
    guard(); return store.put_material({**m.model_dump(),"id":"m"+uuid.uuid4().hex[:8]})
@router.put("/api/materials/{mid}")
def edit(mid:str,m:Material):
    guard(); material(mid); return store.put_material({**m.model_dump(),"id":mid})

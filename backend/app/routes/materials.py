from fastapi import APIRouter,HTTPException
from ..services import store
router=APIRouter()
@router.get("/api/materials")
def materials(): return store.materials()
@router.get("/api/materials/{mid}")
def material(mid:str):
    for m in store.materials():
        if m["id"]==mid: return m
    raise HTTPException(404,"Material not found")

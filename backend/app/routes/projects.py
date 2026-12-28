import io,uuid,datetime as dt
import numpy as np
from PIL import Image,ImageOps
from fastapi import APIRouter,UploadFile,File,Form,HTTPException
from ..utils import UP,GEN,REP,check
from ..schemas import Blank,Update
from ..services import store
from ..services.store import load,save
router=APIRouter()

@router.post("/api/projects/upload")
async def upload(name:str=Form("My house"),file:UploadFile=File(...)):
    raw=await file.read(10*1024*1024+1)
    if len(raw)>10*1024*1024: raise HTTPException(400,"File is larger than 10 MB.")
    try:
        im=Image.open(io.BytesIO(raw)); fmt=im.format
        if fmt not in("JPEG","PNG"): raise ValueError
        im=ImageOps.exif_transpose(im).convert("RGB")
    except Exception: raise HTTPException(400,"Upload a readable JPG or PNG image.")
    if min(im.size)<400 or max(im.size)<600: raise HTTPException(400,"Image resolution is too low (minimum 600 x 400).")
    pid=uuid.uuid4().hex[:8]
    im.save(UP/f"{pid}_original.png")
    im.thumbnail((1600,1600)); im.save(UP/f"{pid}.jpg",quality=88)
    g=np.asarray(im.convert("L"),float)
    lap=4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:]
    if g.std()<10 or g.mean()<25 or g.mean()>240 or lap.var()<8:
        for f in UP.glob(pid+"*"): f.unlink()
        raise HTTPException(400,"This photo cannot be used: it is blank, too dark, too bright or too blurred. Upload a clear daytime photo of the house.")
    warn=[t for bad,t in((g.mean()<50,"Image appears too dark."),(g.mean()>215,"Image appears overexposed."),(lap.var()<40,"Image may be blurred.")) if bad]
    return save(dict(id=pid,name=name.strip() or "My house",created=dt.date.today().isoformat(),width=im.width,height=im.height,
        image=f"/files/uploads/{pid}.jpg",redesigned=None,status="draft",warnings=warn,regions=[],designs={"Design 1":{}},active="Design 1",reference=None))

@router.post("/api/projects")
def create(b:Blank):
    return save(dict(id=uuid.uuid4().hex[:8],name=b.name,created=dt.date.today().isoformat(),image=None,redesigned=None,status="empty",regions=[],designs={"Design 1":{}},active="Design 1",reference=None,warnings=[]))
@router.get("/api/projects")
def projects():
    rows=[x for x in store.rows() if not x.get("parent")]
    return [{k:p[k] for k in("id","name","created","image","status")} for p in rows]
@router.get("/api/projects/{pid}")
def get(pid:str): return load(pid)

@router.put("/api/projects/{pid}")
def update(pid:str,u:Update):
    p=load(pid); body=u.model_dump(exclude_unset=True)
    for k in("name","regions","designs","active","reference","door_ft","plane","planes"):
        if k in body and (k in("reference","plane") or body[k] is not None): p[k]=body[k]
    check(p); return save(p)
@router.delete("/api/projects/{pid}")
def delete(pid:str):
    load(pid)
    for i in [pid]+[x["id"] for x in store.rows() if x.get("parent")==pid]:
        store.remove(i)
        for d in(UP,GEN,REP):
            for f in d.glob(i+"*"): f.unlink()
    return {"ok":True}

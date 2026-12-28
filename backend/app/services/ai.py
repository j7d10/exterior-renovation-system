import time
import base64,hashlib,io,json,os,threading
from functools import lru_cache
import numpy as np,cv2,httpx
from PIL import Image
from fastapi import HTTPException
from ..utils import ROOT,UP,GEN
from ..schemas import Area
from .store import load
from .imaging import masks,redesign

MODEL="@cf/black-forest-labs/flux-2-klein-4b"
LOCK=threading.Lock()
if (ROOT/".env").exists():
    for row in (ROOT/".env").read_text().splitlines():
        if "=" in row and not row.startswith("#"):
            k,v=row.split("=",1); os.environ.setdefault(k.strip(),v.strip().strip("\"'"))

@lru_cache
def sam():
    from ultralytics import SAM
    return SAM("sam2.1_t.pt")

def segment(pid:str,b:Area):
    p=load(pid); path=UP/f"{pid}.jpg"
    if not path.exists(): raise HTTPException(400,"Upload a photo first.")
    x0,x1=sorted((b.x0,b.x1)); y0,y1=sorted((b.y0,b.y1))
    if x1-x0<20 or y1-y0<20: raise HTTPException(422,"Drag a bigger box.")
    try:
        with LOCK: res=sam()(str(path),bboxes=[x0,y0,x1,y1],device="cpu",verbose=False)[0]
    except Exception: raise HTTPException(503,"SAM could not run. See the backend terminal, or draw by hand.")
    pts=[]
    if res.masks is not None and len(res.masks.xy[0])>2:
        pts=cv2.approxPolyDP(res.masks.xy[0].astype(np.float32),3,True)[:,0]
    if len(pts)<3: raise HTTPException(422,"No clear shape found. Draw it by hand.")
    return {"points":[[min(max(round(float(x)),0),p["width"]),min(max(round(float(y)),0),p["height"])] for x,y in pts]}

def ai_path(p):
    key=json.dumps([p["regions"],p["designs"][p["active"]]],sort_keys=True)
    return GEN/f"{p['id']}_ai_{hashlib.md5(key.encode()).hexdigest()[:10]}.jpg"

def flux(image,prompt,size):
    acc,tok=os.getenv("CF_ACCOUNT_ID"),os.getenv("CF_API_TOKEN")
    if not acc or not tok: raise HTTPException(503,"Add CF_ACCOUNT_ID and CF_API_TOKEN to backend/.env, then restart.")
    small=image.copy(); small.thumbnail((511,511)); b=io.BytesIO(); small.save(b,"JPEG",quality=92)
    try:
        r=httpx.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}",headers={"Authorization":f"Bearer {tok}"},
            data={"prompt":prompt,"width":str(size[0]),"height":str(size[1])},files={"input_image_0":("in.jpg",b.getvalue(),"image/jpeg")},timeout=120)
        r.raise_for_status()
        return Image.open(io.BytesIO(base64.b64decode(r.json()["result"]["image"]))).convert("RGB")
    except httpx.HTTPStatusError as e:
        c=e.response.status_code; print(e.response.text)
        raise HTTPException(502,{401:"Cloudflare rejected the token.",403:"The token lacks Workers AI permission.",429:"Free limit reached. It resets at 5:30 AM IST."}.get(c,f"Cloudflare error {c}. See the backend terminal."))
    except Exception: raise HTTPException(502,"AI service did not respond. Check your internet and retry.")

def preview(pid:str):
    p=redesign(pid); f=ai_path(p)
    return {**p,"ai":f"/files/generated/{f.name}" if f.exists() else None}

def generate(pid:str,fresh:bool=False):
    p=redesign(pid); path=ai_path(p)
    if fresh or not path.exists():
        with LOCK:
            out=Image.open(GEN/p["redesigned"].rsplit("/",1)[1]).convert("RGB")
            _,own=masks(p); W,H=out.size; done=0
            for r in p["regions"]:
                m=p["designs"][p["active"]].get(r["id"]); mk=own[r["id"]]
                if not m or not mk.any() or m["unit"]=="running ft": continue
                ys,xs=np.nonzero(mk)
                box=tuple(int(v) for v in (max(xs.min()-64,0),max(ys.min()-64,0),min(xs.max()+64,W),min(ys.max()+64,H)))
                crop=out.crop(box); k=1024/max(crop.size)
                size=[max(256,round(v*k/16)*16) for v in crop.size]
                gen=flux(crop,f"Photorealistic house renovation photo. Turn the flat overlay on the {r['type'].lower()} into real {m['name'].lower()} in the same colour, with natural texture and lighting. Keep the geometry, windows, doors and camera angle exactly unchanged.",size)
                out.paste(gen.resize(crop.size),box[:2],Image.fromarray((mk*255).astype("uint8")).crop(box)); done+=1
            if not done: raise HTTPException(400,"Apply a wall or pillar material first. Railings keep the overlay.")
            out.save(path,quality=92)
    return {"url":f"/files/generated/{path.name}"}

def boxes(im,target):
    acc,tok=os.getenv("CF_ACCOUNT_ID"),os.getenv("CF_API_TOKEN")
    if not acc or not tok: raise RuntimeError("no Cloudflare keys in backend/.env")
    im.thumbnail((1024,1024)); b=io.BytesIO(); im.save(b,"JPEG",quality=85)
    body={"task":"detect","target":target,"image":"data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()}
    for attempt in range(4):
        try:
            r=httpx.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/moondream/moondream3.1-9B-A2B",headers={"Authorization":f"Bearer {tok}"},json=body,timeout=60)
            r.raise_for_status(); break
        except httpx.HTTPError as e:
            code=getattr(getattr(e,"response",None),"status_code",None)
            if attempt==3 or (code and code<500 and code!=429): 
                if code: print(e.response.text[:500])
                raise
            time.sleep(2*(attempt+1))
    data=r.json(); d=data.get("result") or data
    while isinstance(d.get("result"),dict): d=d["result"]
    if "objects" not in d: print(f"No boxes for '{target}'. Reply: {str(data)[:300]}")
    return d.get("objects") or []

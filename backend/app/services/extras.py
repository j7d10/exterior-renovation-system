from concurrent.futures import ThreadPoolExecutor
import io,uuid
from functools import lru_cache
import numpy as np,cv2
from PIL import Image,ImageOps
from fastapi import HTTPException,UploadFile,File
from ..utils import UP
from .store import load,save
from . import ai
TYPES={"wall":"Main Wall","building":"Main Wall","house":"Main Wall","windowpane":"Window","door":"Door","column":"Pillar","railing":"Railing","fence":"Gate Area"}
@lru_cache
def model():
    from transformers import AutoImageProcessor,SegformerForSemanticSegmentation
    n="nvidia/segformer-b0-finetuned-ade-512-512"
    return AutoImageProcessor.from_pretrained(n),SegformerForSemanticSegmentation.from_pretrained(n)
def labels(path):
    import torch
    proc,net=model(); im=Image.open(path).convert("RGB")
    with torch.no_grad(): out=net(**proc(images=im,return_tensors="pt"))
    seg=proc.post_process_semantic_segmentation(out,target_sizes=[im.size[::-1]])[0].numpy()
    return seg,{int(i):n.split(";")[0].split(",")[0].strip() for i,n in net.config.id2label.items()}
def overlap(a,b):
    w=min(a[2],b[2])-max(a[0],b[0]); h=min(a[3],b[3])-max(a[1],b[1])
    if w<=0 or h<=0: return 0
    i=w*h; return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i)
def parts(path,targets,limit=.35):
    im=Image.open(path).convert("RGB"); W,H=im.size; out=[]
    def ask(t):
        try: return ai.boxes(im.copy(),t[1])
        except Exception as err:
            print(f"Detection of '{t[1]}' failed: {err}"); return err
    with ThreadPoolExecutor(2) as pool: results=list(pool.map(ask,targets))
    errors=[x for x in results if isinstance(x,Exception)]
    if len(errors)==len(targets): raise errors[0]
    results=[[] if isinstance(x,Exception) else x for x in results]
    for (kind,_),objects in zip(targets,results):
        kept=[]
        for o in objects:
            v=[o[k] for k in("x_min","y_min","x_max","y_max")]
            sx,sy=(W,H) if max(v)<=1.5 else (1,1)
            x0,x1=[min(max(round(n*sx),0),W) for n in(v[0],v[2])]; y0,y1=[min(max(round(n*sy),0),H) for n in(v[1],v[3])]
            box=(x0,y0,x1,y1)
            if x1-x0<8 or y1-y0<5 or (x1-x0)*(y1-y0)>limit*W*H or any(overlap(box,k)>.5 for k in kept): continue
            kept.append(box)
        out+=[{"type":kind,"points":[[a,b],[c,b],[c,d],[a,d]]} for a,b,c,d in kept[:30]]
    return out
TARGETS=[("Balcony","balcony"),("Parapet Wall","parapet wall at the top of the building"),("Roof Edge","roof edge"),("Pillar","pillar or column"),("Gate Area","gate"),("Railing","railing"),("Door","door"),("Window","window")]
def detect(pid:str):
    load(pid); path=UP/f"{pid}.jpg"
    if not path.exists(): raise HTTPException(400,"Upload a photo first.")
    try: seg,names=labels(path)
    except Exception as e:
        print(e); seg,names=np.zeros((1,1),int),{}
    local=[]
    for kind in dict.fromkeys(TYPES.values()):
        mask=np.isin(seg,[i for i,n in names.items() if TYPES.get(n)==kind]).astype(np.uint8)
        for c in cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]:
            pts=cv2.approxPolyDP(c,3,True)[:,0]
            if cv2.contourArea(c)>.004*seg.size and len(pts)>2: local.append({"type":kind,"points":pts.tolist()})
    try:
        found=parts(path,TARGETS)
        walls=[x for x in local if x["type"]=="Main Wall"] or parts(path,[("Main Wall","house")],.95)
    except Exception as e:
        print("Cloudflare detection failed:",e)
        code=getattr(getattr(e,"response",None),"status_code",None)
        raise HTTPException(502,f"Window and balcony detection failed ({'Cloudflare error '+str(code) if code else e}). Try again in a moment. The backend terminal has the details.")
    kinds={x["type"] for x in found}
    found=walls+[x for x in local if x["type"]!="Main Wall" and x["type"] not in kinds]+found
    if not found: raise HTTPException(422,"No building structure could be identified confidently.")
    return found[:60]
async def photo(pid:str,file:UploadFile=File(...)):
    p=load(pid); raw=await file.read(10*1024*1024+1)
    if len(p.get("views",[]))>=4: raise HTTPException(400,"A project can have up to 4 extra photos.")
    try:
        im=Image.open(io.BytesIO(raw))
        if len(raw)>10*1024*1024 or im.format not in("JPEG","PNG") or min(im.size)<400: raise ValueError
        im=ImageOps.exif_transpose(im).convert("RGB")
    except Exception: raise HTTPException(400,"Use a readable JPG or PNG, under 10 MB and at least 400 px.")
    im.thumbnail((1600,1600)); name=f"{pid}_view_{uuid.uuid4().hex[:6]}.jpg"; im.save(UP/name)
    p.setdefault("views",[]).append(f"/files/uploads/{name}"); return save(p)

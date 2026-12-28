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
def parts(path):
    im=Image.open(path).convert("RGB"); W,H=im.size; out=[]
    for kind,target in(("Balcony","balcony"),("Parapet Wall","roof parapet wall"),("Roof Edge","roof edge")):
        for o in ai.boxes(im,target)[:5]:
            v=[o[k] for k in("x_min","y_min","x_max","y_max")]
            sx,sy=(W,H) if max(v)<=1.5 else (1,1)
            x0,x1=(min(max(round(n*sx),0),W) for n in(v[0],v[2])); y0,y1=(min(max(round(n*sy),0),H) for n in(v[1],v[3]))
            if x1-x0>10 and y1-y0>4: out.append({"type":kind,"points":[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]})
    return out
def detect(pid:str):
    load(pid); path=UP/f"{pid}.jpg"
    if not path.exists(): raise HTTPException(400,"Upload a photo first.")
    try: seg,names=labels(path)
    except Exception as e:
        print(e); seg,names=np.zeros((1,1),int),{}
    found=[]
    for kind in dict.fromkeys(TYPES.values()):
        mask=np.isin(seg,[i for i,n in names.items() if TYPES.get(n)==kind]).astype(np.uint8)
        for c in cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]:
            pts=cv2.approxPolyDP(c,3,True)[:,0]
            if cv2.contourArea(c)>.004*seg.size and len(pts)>2: found.append({"type":kind,"points":pts.tolist()})
    found=found[:20]
    try: found+=parts(path)
    except Exception as e: print("Balcony, parapet and roof edge detection skipped:",e)
    if not found: raise HTTPException(422,"No building structure could be identified confidently.")
    return found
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

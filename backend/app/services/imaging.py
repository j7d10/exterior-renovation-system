import numpy as np,cv2
from PIL import Image,ImageDraw
from fastapi import HTTPException
from ..utils import UP,GEN,OPEN
from ..schemas import Area
from .store import load,save,mark

def masks(p):
    """Each pixel belongs to one region: later beats earlier; windows and doors beat all."""
    raw={}
    for r in p["regions"]:
        m=Image.new("1",(p["width"],p["height"])); ImageDraw.Draw(m).polygon([tuple(x) for x in r["points"]],fill=1); raw[r["id"]]=np.array(m)
    taken=np.zeros((p["height"],p["width"]),bool); own={}
    for r in sorted(p["regions"],key=lambda r:r["type"] in OPEN)[::-1]:
        own[r["id"]]=raw[r["id"]]&~taken; taken|=raw[r["id"]]
    return raw,own

def redesign(pid:str):
    p=load(pid); d=p["designs"][p["active"]]
    if not p["image"] or not d: raise HTTPException(400,"Apply a material to at least one region first.")
    a=np.asarray(Image.open(UP/f"{pid}.jpg"),float); out=a.copy()
    H,W=a.shape[:2]; y,x=np.mgrid[0:H,0:W]; u=max(8,W//50); rng=np.random.default_rng(1)
    _,own=masks(p)
    for rid,mask in own.items():
        Image.fromarray((mask*255).astype("uint8")).save(GEN/f"{pid}_mask_{rid}.png")
        m=d.get(rid)
        if not m or not mask.any(): continue
        i=m["id"]; pat=np.ones((H,W)); alpha=.82
        if i=="stone":
            row=y//u; bx=(x+(row%3)*u)//(u*2); pat=.82+rng.random(997)[(row*31+bx*17)%997]*.35; pat[(y%u<2)|((x+(row%3)*u)%(u*2)<2)]=.6
        elif i=="tile": pat[(y%u<2)|(x%u<2)]=1.4
        elif i=="texture": pat=rng.normal(1,.09,(H,W))
        elif i=="panel": pat[x%u<3]=.6
        elif i=="glass": alpha=.45; pat[x%(u*3)<3]=1.5
        elif i=="metal": alpha=np.where((x%(u//2+1)<3)|(y%(u*3)<4),.95,.12)[mask][:,None]
        g=a.mean(2); shade=np.clip(g/max(g[mask].mean(),1),.45,1.4)
        col=np.array([int(m["color"][k:k+2],16) for k in(1,3,5)],float)
        new=col*(shade*pat)[mask][:,None]
        out[mask]=a[mask]*(1-alpha)+new*alpha
    Image.fromarray(out.clip(0,255).astype("uint8")).save(GEN/f"{pid}_{p['active'].replace(' ','_')}.jpg",quality=90)
    p["redesigned"]=f"/files/generated/{pid}_{p['active'].replace(' ','_')}.jpg"; p["status"]="designed"
    mark(pid,redesigned=p["redesigned"],status="designed"); return p


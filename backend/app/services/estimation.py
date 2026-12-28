import json,math
import numpy as np,cv2
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..database import db
from ..models import Estimate
from ..utils import OPEN
from .calc import line
from .store import load
from .imaging import masks

def box(r):
    xs,ys=zip(*r["points"]); return max(xs)-min(xs),max(ys)-min(ys)
def scale(p):
    ref=p.get("reference")
    if ref: return ref["feet"]/math.dist(*ref["points"]),"Reference-based estimate",f"Reference line = {ref['feet']} ft"
    for r in p["regions"]:
        if r["type"]=="Door" and box(r)[1]>0: d=p.get("door_ft") or 7; return d/box(r)[1],"Assumption-based estimate",f"Door assumed {d} ft high"
    return 40/p["width"],"Assumption-based estimate","Photo width assumed to cover 40 ft"

def plane(p,mask):
    best,share=None,.5*mask.sum()
    for q in p.get("planes") or ([p["plane"]] if p.get("plane") else []):
        pts=sorted(q["points"],key=lambda a:a[1]); t,b=sorted(pts[:2]),sorted(pts[2:])
        src=np.float32([t[0],t[1],b[1],b[0]]); W,H=q["width"],q["height"]
        quad=np.zeros(mask.shape,np.uint8); cv2.fillPoly(quad,[src.astype(np.int32)],1)
        n=(mask&(quad>0)).sum()
        if n and n>=share: best,share=cv2.getPerspectiveTransform(src,np.float32([[0,0],[W,0],[W,H],[0,H]])),n
    return best
def flat(M,mask):
    ys,xs=np.nonzero(mask); d=M[2,0]*xs+M[2,1]*ys+M[2,2]
    return float(np.sum(np.abs(np.linalg.det(M)/d**3)))

def estimate(pid:str):
    p=load(pid)
    if not p["image"]: raise HTTPException(400,"Upload a photo first.")
    s,method,note=scale(p); raw,own=masks(p); rows=[]; cats={}
    for r in p["regions"]:
        if r["type"] in OPEN: continue
        M=plane(p,raw[r["id"]]); uw,uh=float(r.get("w") or 0),float(r.get("h") or 0)
        if M is None: bw,bh=(v*s for v in box(r)); area=lambda m:m.sum()*s*s
        else: bw,bh=np.ptp(cv2.perspectiveTransform(np.float32([r["points"]]),M)[0],axis=0).tolist(); area=lambda m,M=M:flat(M,m)
        w,h=uw or bw,uh or bh
        how="User measured" if uw and uh else "Manual correction" if uw or uh else "Perspective-corrected estimate" if M is not None else method
        if r["type"]=="Railing": amount=w+float(r.get("extra") or 0); unit="running ft"
        else:
            unit="sq ft"
            if r["type"]=="Pillar":
                dp=float(r.get("depth") or w); n=int(r.get("sides") or 3)
                amount={1:w,2:w+dp,3:w+2*dp,4:2*w+2*dp}[n]*h
            elif uw or uh:
                openings=sum(area(raw[r["id"]]&own[o["id"]]) for o in p["regions"] if o["type"] in OPEN)
                amount=max(w*h-openings,0)
            else: amount=area(own[r["id"]])
        amount=round(float(amount),2)
        row=dict(id=r["id"],section=r["type"],source=r.get("source","Hand-drawn"),width=round(w,2),height=round(h,2),amount=amount,unit=unit,method=how,confirmed=bool(r.get("confirmed")))
        m=p["designs"][p["active"]].get(r["id"])
        if m and (m["unit"]=="running ft")==(unit=="running ft"):
            row.update(color=m["color"],category=m["category"],material=m["name"],rate=m["rate"],labour_rate=m["labour"],coverage=m["coverage"],wastage=m["wastage"],coats=m["coats"],**{("qty_"+k if k in("base","waste","final","unit") else k):v for k,v in line(m,amount).items() if k!="cost"})
            c=cats.setdefault(m["category"],dict(material=0,labour=0,total=0))
            c["material"]+=row["material_cost"]; c["labour"]+=row["labour_cost"]; c["total"]+=row["total"]
        rows.append(row)
    res=dict(design=p["active"],assumption=note+("; marked wall corrected for perspective" if p.get("planes") or p.get("plane") else ""),rows=rows,categories=cats,
        cladding_area=round(sum(x["amount"] for x in rows if x.get("category")=="Stone Cladding"),2),
        grand_total=round(sum(c["total"] for c in cats.values()),2),total_area=round(sum(x["amount"] for x in rows if x["unit"]=="sq ft"),2))
    with Session(db) as s:
        s.merge(Estimate(id=f"{pid}:{p['active']}",project_id=pid,data=json.dumps(res))); s.commit()
    return res


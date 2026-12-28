from pathlib import Path
from fastapi import HTTPException
import math
ROOT=Path(__file__).resolve().parents[2]
import os
DATA=Path(os.getenv("DATA_DIR") or ROOT)
UP,GEN,REP=(DATA/n for n in("uploads","generated","reports"))
for d in(UP,GEN,REP): d.mkdir(exist_ok=True)
OPEN=("Window","Door")

def check(p):
    for r in p["regions"]:
        pts=r.get("points",[])
        if len(pts)<3 or any(not(0<=x<=p["width"] and 0<=y<=p["height"]) for x,y in pts): raise HTTPException(422,"Each region needs 3+ points inside the image.")
        if any(float(r.get(k) or 0)<0 for k in("w","h","depth","extra")): raise HTTPException(422,"Dimensions cannot be negative.")
    for d in p["designs"].values():
        for m in d.values():
            if min(m["rate"],m["labour"],m["wastage"])<0 or min(m["coverage"],m["coats"],m["tile_w"],m["tile_h"])<=0: raise HTTPException(422,"Rates cannot be negative; coverage, coats and tile size must be above zero.")
    ref=p.get("reference")
    if ref and (ref["feet"]<=0 or math.dist(*ref["points"])<2): raise HTTPException(422,"Reference length must be above zero.")

    if p["active"] not in p["designs"]: raise HTTPException(422,"That design version does not exist.")
    kinds={r["id"]:r["type"] for r in p["regions"]}
    for d in p["designs"].values():
        for rid,m in d.items():
            if rid in kinds and (kinds[rid] in OPEN or (m.get("unit")=="running ft")!=(kinds[rid]=="Railing")): raise HTTPException(422,"That material does not suit this section.")
    for q in p.get("planes") or []:
        import cv2,numpy as np
        if len(cv2.convexHull(np.float32(q["points"])))<4: raise HTTPException(422,"The four corners must form a four-sided shape.")
from contextvars import ContextVar
current=ContextVar("user",default=None)

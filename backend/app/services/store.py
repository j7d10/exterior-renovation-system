import json
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..utils import current
from ..database import db,Base
from ..models import Project,Region,Assignment,Material,Estimate
from .calc import MATERIALS
COLS=("id","name","category","unit","coverage","rate","labour","wastage")
def init():
    Base.metadata.create_all(db)
    with Session(db) as s:
        for m in MATERIALS:
            if not s.get(Material,m["id"]): s.add(Material(**{k:m[k] for k in COLS},extra=json.dumps({k:v for k,v in m.items() if k not in COLS})))
        s.commit()
def materials():
    with Session(db) as s: return [{**{k:getattr(m,k) for k in COLS},**json.loads(m.extra)} for m in s.query(Material)]
def load(pid):
    with Session(db) as s:
        row=s.get(Project,pid)
        if not row: raise HTTPException(404,"Project not found")
        p=json.loads(row.data)
        if p.get("owner")!=current.get(): raise HTTPException(404,"Project not found")
        p["regions"]=[dict(id=r.id,type=r.type,points=json.loads(r.points),**json.loads(r.measurement)) for r in s.query(Region).filter_by(project_id=pid).order_by(Region.position)]
        p["designs"]={n:{} for n in p.pop("design_names")}
        for a in s.query(Assignment).filter_by(project_id=pid): p["designs"][a.design][a.region_id]=json.loads(a.saved_rates)
        if p["active"] not in p["designs"]: p["active"]=next(iter(p["designs"]))
        return p
def save(p):
    p.setdefault("owner",current.get()); pid=p["id"]; data={k:v for k,v in p.items() if k not in("regions","designs")}; data["design_names"]=list(p["designs"])
    with Session(db) as s:
        s.merge(Project(id=pid,data=json.dumps(data)))
        for T in(Region,Assignment): s.query(T).filter_by(project_id=pid).delete()
        for i,r in enumerate(p["regions"]):
            s.add(Region(project_id=pid,id=r["id"],position=i,type=r["type"],points=json.dumps(r["points"]),measurement=json.dumps({k:v for k,v in r.items() if k not in("id","type","points")}|{"mask_path":f"generated/{pid}_mask_{r['id']}.png"})))
        ids={r["id"] for r in p["regions"]}
        for n,d in p["designs"].items():
            for rid,m in d.items():
                if rid in ids: s.add(Assignment(project_id=pid,design=n,region_id=rid,material_id=m["id"],saved_rates=json.dumps(m)))
        s.commit()
    return p
def rows():
    with Session(db) as s: return [d for d in (json.loads(r.data) for r in s.query(Project)) if d.get("owner")==current.get()]
def remove(pid):
    with Session(db) as s:
        for T in(Region,Assignment,Estimate): s.query(T).filter_by(project_id=pid).delete()
        s.query(Project).filter_by(id=pid).delete(); s.commit()
def mark(pid,**k):
    with Session(db) as s:
        row=s.get(Project,pid); row.data=json.dumps({**json.loads(row.data),**k}); s.commit()
def put_material(m):
    with Session(db) as s:
        s.merge(Material(**{k:m[k] for k in COLS},extra=json.dumps({k:v for k,v in m.items() if k not in COLS}))); s.commit()
    return m

import hashlib,hmac,secrets,json
from fastapi import APIRouter,HTTPException,Response
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from ..database import db
from ..models import User,Project
from ..utils import current
router=APIRouter(prefix="/api/auth")
class Cred(BaseModel):
    username:str=Field(min_length=3,max_length=30,pattern=r"^\w+$"); password:str=Field(min_length=8,max_length=100)
def digest(pw,salt): return hashlib.pbkdf2_hmac("sha256",pw.encode(),bytes.fromhex(salt),200_000).hex()
def find(token):
    if not token: return None
    with Session(db) as s:
        u=s.query(User).filter_by(token=token).first(); return u.id if u else None
def start(res,u):
    res.set_cookie("session",u.token,httponly=True,samesite="lax",max_age=604800); return {"username":u.id}
@router.post("/register")
def register(c:Cred,res:Response):
    with Session(db) as s:
        if s.get(User,c.username): raise HTTPException(409,"That username is taken.")
        first=not s.query(User).count(); salt=secrets.token_hex(16)
        u=User(id=c.username,salt=salt,hash=digest(c.password,salt),token=secrets.token_hex(32)); s.add(u)
        if first:
            for r in s.query(Project):
                d=json.loads(r.data); d.setdefault("owner",c.username); r.data=json.dumps(d)
        s.commit(); return start(res,u)
@router.post("/login")
def login(c:Cred,res:Response):
    with Session(db) as s:
        u=s.get(User,c.username)
        if not u or not hmac.compare_digest(u.hash,digest(c.password,u.salt)): raise HTTPException(401,"Wrong username or password.")
        return start(res,u)
@router.get("/me")
def me(): return {"username":current.get(),"admin":is_admin(current.get())}
@router.post("/logout")
def logout(res:Response):
    with Session(db) as s:
        s.get(User,current.get()).token=secrets.token_hex(32); s.commit()
    res.delete_cookie("session"); return {"ok":True}
import os
from sqlalchemy import text
def is_admin(name):
    if os.getenv("ADMIN_USER"): return name==os.getenv("ADMIN_USER")
    with Session(db) as s: return s.query(User).order_by(text("rowid")).first().id==name

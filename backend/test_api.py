import io,os,importlib.util,uuid
os.environ["CF_ACCOUNT_ID"]=os.environ["CF_API_TOKEN"]=""
import numpy as np
from PIL import Image
from pypdf import PdfReader
from fastapi.testclient import TestClient
from app.main import app
from app.services import ai,extras
c,other=TestClient(app),TestClient(app)
def png(size):
    b=io.BytesIO(); Image.new("RGB",size,"brown").save(b,"PNG"); return b.getvalue()
def up(data,n="a.png"): return c.post("/api/projects/upload",files={"file":(n,data)})
def login(cl): assert cl.post("/api/auth/register",json={"username":"t"+uuid.uuid4().hex[:8],"password":"password123"}).status_code==200
assert c.get("/api/projects").status_code==401
login(c); login(other)
assert up(b"hello","a.txt").status_code==400 and up(b"broken").status_code==400 and up(png((100,100))).status_code==400
p=up(png((900,600))).json(); u="/api/projects/"+p["id"]
assert other.get(u).status_code==404 and other.get(p["image"]).status_code==404 and other.get("/api/projects").json()==[] and c.get(p["image"]).status_code==200
def rect(i,t,x0,y0,x1,y1,**k): return dict(id=i,type=t,points=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],**k)
paint,stone=(c.get("/api/materials/"+i).json() for i in("paint","stone"))
wall,win=rect("R1","Main Wall",0,0,199,99,w=20,h=10),rect("R2","Window",10,10,49,59)
def put(**k): return c.put(u,json=k)
assert put(regions=[wall,win,rect("R3","Door",60,10,89,79)],designs={"Design 1":{"R1":paint}},reference={"points":[[0,0],[100,0]],"feet":10}).status_code==200
total=lambda:c.post(u+"/estimation").json()["grand_total"]
assert c.post(u+"/estimation").json()["rows"][0]["amount"]==159
old=total(); put(designs={"Design 1":{"R1":{**paint,"rate":900}}}); assert total()>old
put(designs={"Design 1":{"R1":paint},"Design 2":{"R1":stone}},active="Design 2")
assert c.get(u).json()["designs"]["Design 1"]["R1"]["id"]=="paint"
assert put(active="Nope").status_code==422 and put(name="  ").status_code==422 and put(designs={"Design 2":{"R2":paint}}).status_code==422
assert put(reference={"points":[[0,0],[9,0]],"feet":-1}).status_code==422
assert len(put(regions=[{**wall,"type":"Balcony"},win]).json()["regions"])==2 and c.get(u).json()["regions"][0]["type"]=="Balcony"
assert c.post(u+"/ai").status_code==503
ai.flux=lambda image,prompt,size:Image.new("RGB",tuple(size),"green")
assert c.post(u+"/ai").status_code==200
assert c.post(u+"/photos",files={"file":("b.png",png((800,600)))}).status_code==200
pdf=c.get(u+"/report"); assert pdf.status_code==200 and len(PdfReader(io.BytesIO(pdf.content)).pages)==5
seg=np.ones((600,900),int); seg[100:500,100:800]=0
extras.labels=lambda path:(seg,{0:"wall",1:"sky"})
assert c.post(u+"/detect").json()[0]["type"]=="Main Wall"
assert c.delete(u).status_code==200
print("All API tests passed")

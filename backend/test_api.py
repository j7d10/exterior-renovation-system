import io,os,tempfile,uuid
os.environ["ADMIN_USER"]=""
os.environ["DATA_DIR"]=tempfile.mkdtemp()
os.environ["CF_ACCOUNT_ID"]=os.environ["CF_API_TOKEN"]=""
import numpy as np
from PIL import Image,ImageDraw
from pypdf import PdfReader
from fastapi.testclient import TestClient
from app.main import app
from app.services import ai,extras
c,other=TestClient(app),TestClient(app)
def png(size):
    b=io.BytesIO(); im=Image.new("RGB",size,"brown"); [ImageDraw.Draw(im).line([(x,0),(x,size[1])],fill="white",width=3) for x in range(0,size[0],40)]; im.save(b,"PNG"); return b.getvalue()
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
ai.boxes=lambda im,target:[]
extras.labels=lambda path:(seg,{0:"wall",1:"sky"})
assert c.post(u+"/detect").json()[0]["type"]=="Main Wall"
assert c.delete(u).status_code==200
m=dict(name="Brick",category="Tiles",unit="sq ft",coverage=1,rate=100,labour=10,wastage=5,color="#aa5533")
assert other.post("/api/materials",json=m).status_code==403
new=c.post("/api/materials",json=m); assert new.status_code==200,new.text
mid="/api/materials/"+new.json()["id"]
assert c.put(mid,json={**m,"rate":120}).json()["rate"]==120 and c.post("/api/materials",json={**m,"coverage":0}).status_code==422
u="/api/projects/"+up(png((900,600))).json()["id"]
pts=[[100,100],[700,150],[700,450],[100,500]]
assert c.put(u,json={"regions":[{"id":"R1","type":"Main Wall","points":pts}],"designs":{"Design 1":{"R1":c.get(mid).json()}},"plane":{"points":pts,"width":20,"height":10}}).status_code==200
row=c.post(u+"/estimation").json()["rows"][0]
assert abs(row["amount"]-200)<5 and row["method"]=="Perspective-corrected estimate" and row["qty_unit"]=="tiles",row
assert c.put(u,json={"plane":None}).status_code==200 and c.post(u+"/estimation").json()["rows"][0]["method"]!="Perspective-corrected estimate"
ai.boxes=lambda im,target:[{"x_min":.1,"y_min":.1,"x_max":.5,"y_max":.4}]
assert any(x["type"]=="Balcony" for x in c.post(u+"/detect").json())
child=c.post(u+"/photos",files={"file":("b.png",png((900,600)))}); assert child.status_code==200,child.text
assert len(c.get(u+"/group").json())==2 and len(c.get("/api/projects").json())==1
a,b=[[0,0],[199,0],[199,99],[0,99]],[[300,0],[499,0],[499,99],[300,99]]
reg=lambda i,q:{"id":i,"type":"Main Wall","points":q}
assert c.put(u,json={"regions":[reg("R1",a),reg("R2",b)],"planes":[{"points":a,"width":20,"height":10},{"points":b,"width":40,"height":10}]}).status_code==200
x,y=[r["amount"] for r in c.post(u+"/estimation").json()["rows"]]; assert abs(x-200)<5 and abs(y-400)<8,(x,y)
assert c.get(u+"/report-all").status_code==200
assert c.delete(u).status_code==200 and c.get("/api/projects/"+child.json()["id"]).status_code==404
for shade in("black","white","gray"):
    j=io.BytesIO(); Image.new("RGB",(900,600),shade).save(j,"PNG"); assert up(j.getvalue()).status_code==400,shade
u="/api/projects/"+up(png((900,600))).json()["id"]
paint=c.get("/api/materials/paint").json()
def look(color):
    r=c.put(u,json={"regions":[{"id":"R1","type":"Main Wall","points":[[0,0],[300,0],[300,300],[0,300]]}],"designs":{"Design 1":{"R1":{**paint,"color":color}}}})
    assert r.status_code==200,r.text
    return Image.open(io.BytesIO(c.get(c.post(u+"/redesign").json()["redesigned"]).content)).getpixel((100,100))
assert look("#f4f1ea")!=look("#7f9bb3")
assert c.put(u,json={"designs":{"Design 1":{"R1":{**paint,"color":"red"}}}}).status_code==422
assert c.get(u+"/report").status_code==200
print("All API tests passed")

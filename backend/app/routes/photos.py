import io
from fastapi import APIRouter,UploadFile,File,HTTPException
from fastapi.responses import FileResponse
from pypdf import PdfWriter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table
from ..utils import REP
from ..services import store
from ..services.store import load,save
from ..services.estimation import estimate
from ..services.report import report
from .projects import upload
router=APIRouter()
def kids(root): return [x for x in store.rows() if x.get("parent")==root]
def members(pid):
    root=load(pid).get("parent") or pid
    return root,[load(root)]+[load(x["id"]) for x in kids(root)]
async def add_photo(pid:str,file:UploadFile=File(...)):
    root=load(pid).get("parent") or pid; n=len(kids(root))+2
    if n>5: raise HTTPException(400,"A project can have up to 5 photos.")
    child=await upload(f"{load(root)['name']} (photo {n})",file)
    child["parent"]=root; return save(child)
def group(pid:str):
    return [{"id":p["id"],"label":f"Photo {i+1}","total":estimate(p["id"])["grand_total"] if p["image"] else 0} for i,p in enumerate(members(pid)[1])]
def report_all(pid:str):
    root,all_=members(pid); out=PdfWriter(); rows=[["Photo","Total (Rs.)"]]; total=0
    for i,p in enumerate(all_):
        if not p["image"] or not p["designs"][p["active"]]: continue
        out.append(report(p["id"]).path); t=estimate(p["id"])["grand_total"]; total+=t; rows.append([f"Photo {i+1}",f"{t:,.2f}"])
    if len(rows)==1: raise HTTPException(400,"Apply a material first.")
    st=getSampleStyleSheet(); b=io.BytesIO()
    SimpleDocTemplate(b).build([Paragraph("Facade Theory: all photos",st["Heading1"]),Table(rows),Paragraph(f"Combined total: Rs. {total:,.2f}. Mark each wall on one photo only, or it is counted twice.",st["BodyText"])])
    b.seek(0); out.append(b); path=REP/f"{root}_all.pdf"; out.write(path)
    return FileResponse(path,filename=f"renovation_{root}_all.pdf",media_type="application/pdf")
router.post("/api/projects/{pid}/photos")(add_photo)
router.get("/api/projects/{pid}/group")(group)
router.get("/api/projects/{pid}/report-all")(report_all)

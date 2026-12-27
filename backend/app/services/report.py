import datetime as dt
from PIL import Image
from fastapi.responses import FileResponse
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,PageBreak,Spacer,Image as RImg
from ..utils import ROOT,REP
from .imaging import redesign
from .estimation import estimate
from .ai import ai_path

def report(pid:str):
    p=redesign(pid); e=estimate(pid); st=getSampleStyleSheet(); path=REP/f"{pid}.pdf"
    ai=ai_path(p)
    if ai.exists(): p["redesigned"]=f"/files/generated/{ai.name}"
    H=lambda t:Paragraph(t,st["Heading1"]); T=lambda t:Paragraph(t,st["BodyText"])
    esc=lambda t:t.replace("&","&amp;").replace("<","&lt;")
    def img(url,w=500,h=300):
        f=ROOT/url.removeprefix("/files/"); iw,ih=Image.open(f).size; k=min(w/iw,h/ih); return RImg(str(f),iw*k,ih*k)
    def table(d): return Table([[Paragraph(str(c),st["BodyText"]) for c in r] for r in d],style=[("GRID",(0,0),(-1,-1),.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")],repeatRows=1)
    done=[r for r in e["rows"] if "material" in r]
    story=[H("Facade Theory: Exterior Renovation Report"),T(f"Project: {esc(p['name'])}<br/>ID: {pid}<br/>Date: {dt.date.today()}"),Spacer(1,12),img(p["image"],500,360),*([Table([[img(v,110,80) for v in p["views"]]])] if p.get("views") else []),PageBreak(),
      H("Redesigned preview: "+p["active"]),Table([["Before",f"After ({'AI-generated' if ai.exists() else 'material overlay'}, conceptual)"],[img(p["image"],220,300),img(p["redesigned"],220,300)]]),Spacer(1,12),
      table([["Section","Material"]]+[[r["section"],r["material"]] for r in done]),PageBreak(),
      H("Areas and quantities"),T(e["assumption"]+f". Total cladding area: {e['cladding_area']} sq ft."),
      table([["Section","Area / length","Method","Quantity","Wastage %"]]+[[r["section"],f"{r['amount']} {r['unit']}",r["method"]+"; outline: "+r["source"],f"{r.get('qty_final','-')} {r.get('qty_unit','')}",r.get("wastage","-")] for r in e["rows"]]),PageBreak(),
      H("Cost estimate (Rs.)"),table([["Section","Material rate","Material cost","Labour rate","Labour cost","Total"]]+[[r["section"],r["rate"],r["material_cost"],r["labour_rate"],r["labour_cost"],r["total"]] for r in done]),Spacer(1,12),
      table([["Category","Material","Labour","Total"]]+[[k,*[round(v,2) for v in c.values()]] for k,c in e["categories"].items()]),H(f"Grand total: Rs. {e['grand_total']:,.2f}"),PageBreak(),
      H("Assumptions and limitations")]+[T("- "+t) for t in(e["assumption"],"Measurements are approximate; perspective and depth are not corrected.","Rates are configurable sample rates, not market quotations.","Previews are overlays or AI concepts, not architectural drawings.","Regions are drawn manually or with SAM 2 and checked by the user.","This report is advisory, not a construction quotation or structural document.")]
    SimpleDocTemplate(str(path)).build(story)
    return FileResponse(path,filename=f"renovation_{pid}.pdf",media_type="application/pdf")


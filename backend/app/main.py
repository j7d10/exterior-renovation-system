from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .utils import ROOT,UP,GEN
from .services import store
from .routes import auth,projects,materials,redesign,estimation,report
store.init()
app=FastAPI(title="Exterior Renovation API")
for m in(auth,projects,materials,redesign,estimation,report): app.include_router(m.router)
app.mount("/files/uploads",StaticFiles(directory=UP))
app.mount("/files/generated",StaticFiles(directory=GEN))
dist=ROOT.parent/"frontend"/"dist"
if dist.exists(): app.mount("/",StaticFiles(directory=dist,html=True))

from fastapi import Request,HTTPException
from fastapi.responses import JSONResponse
from .utils import current
@app.middleware("http")
async def guard(req:Request,call_next):
    path=req.url.path
    if path.startswith(("/api/","/files/")) and path not in("/api/auth/login","/api/auth/register"):
        user=auth.find(req.cookies.get("session"))
        if not user: return JSONResponse({"detail":"Please log in."},401)
        current.set(user)
        if path.startswith("/files/"):
            try: store.load(path.rsplit("/",1)[1][:8])
            except HTTPException: return JSONResponse({"detail":"Not found"},404)
    return await call_next(req)

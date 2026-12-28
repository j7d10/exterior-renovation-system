from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .utils import ROOT,UP,GEN
from .services import store
from .routes import photos,auth,projects,materials,redesign,estimation,report
store.init()
app=FastAPI(title="Exterior Renovation API")
for m in(photos,auth,projects,materials,redesign,estimation,report): app.include_router(m.router)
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

from fastapi.exceptions import RequestValidationError
@app.exception_handler(RequestValidationError)
async def invalid(req,e):
    x=e.errors()[0]; return JSONResponse({"detail":f"Check {x['loc'][-1]}: {x['msg']}"},422)
@app.exception_handler(Exception)
async def crashed(req,e):
    return JSONResponse({"detail":"The server hit an error. See the backend terminal."},500)

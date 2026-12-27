from fastapi import APIRouter
from ..services.estimation import estimate
router=APIRouter()
router.post("/api/projects/{pid}/estimation")(estimate)

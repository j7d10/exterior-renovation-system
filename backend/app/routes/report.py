from fastapi import APIRouter
from ..services.report import report
router=APIRouter()
router.get("/api/projects/{pid}/report")(report)

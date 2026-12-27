from fastapi import APIRouter
from ..services.ai import preview,segment,generate
router=APIRouter()
router.post("/api/projects/{pid}/redesign")(preview)
router.post("/api/projects/{pid}/segment")(segment)
router.post("/api/projects/{pid}/ai")(generate)
from ..services.extras import detect,photo
router.post("/api/projects/{pid}/detect")(detect)
router.post("/api/projects/{pid}/photos")(photo)

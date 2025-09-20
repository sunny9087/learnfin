from datetime import datetime
from fastapi import APIRouter

router = APIRouter(tags=["system"])

@router.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat() + "Z"}

@router.get("/version")
def version():
    return {"name": "LearnFin API", "version": "0.1.0"}

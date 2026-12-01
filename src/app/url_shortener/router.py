from fastapi import APIRouter

router = APIRouter()

@router.post("/")
def create_short_url():
    return {"message": "create a short url"}

@router.get("/{code}")
def code():
    return {"message": "create some type of code"}

@router.get("/stats")
def get_stats():
    return {"message": "some type of stats here"}

@router.get("healthz")
def get_healthz():
    return {"message": "check if the process is up"}

@router.get("/readyz")
def get_readyz():
    return {"message"}
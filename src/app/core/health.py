from fastapi import APIRouter

router = APIRouter()


@router.get("/healthz")
def get_healthz():
    return {"message": "check if the process is up"}

@router.get("/readyz")
def get_readyz():
    return {"message"}
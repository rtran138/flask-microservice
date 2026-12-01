from fastapi import APIRouter
import 

router = APIRouter()

@router.post("/urls")
def create_short_url():
    return {"message": "create a short url"}

@router.get("/{code}")
def code():
    return {"message": "create some type of code"}

@router.get("/stats")
def get_stats():
    return {"message": "some type of stats here"}


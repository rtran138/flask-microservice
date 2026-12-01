from fastapi import APIRouter
from src.app.url_shortener.utils import base62_encode, hash_url
from src.app.url_shortener.schemas import ShortenRequest
router = APIRouter()

@router.post("/")
def create_short_url(payload: ShortenRequest):
    print(payload.url)

    hashed_url = hash_url(payload.url)

    return {"message": "create a short url"}

@router.get("/{code}")
def code():
    return {"message": "create some type of code"}

@router.get("/stats")
def get_stats():
    return {"message": "some type of stats here"}


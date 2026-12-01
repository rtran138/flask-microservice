from fastapi import FastAPI, APIRouter
from src.app.url_shortener.router import router as url_shortener_router
from src.app.core.health import router as health_router


app = FastAPI(title="URL Shortener", version = "0.1.0")

app.include_router(url_shortener_router, prefix="/urls", tags=["url_shortener"])
app.include_router(health_router, tags=["health"])



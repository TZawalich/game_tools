from fastapi import FastAPI, APIRouter
from backend.routers import cards, auth, admin

app = FastAPI()
api = APIRouter(prefix="/api")

@api.get("/health")
def health():
    return {"status": "ok"}

api.include_router(cards.router)
api.include_router(auth.router)
api.include_router(admin.router)
app.include_router(api)

from fastapi import FastAPI, APIRouter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from backend.routers import cards, auth, admin
from backend.rate_limit import limiter

app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler) # pyright: ignore[reportArgumentType]
app.add_middleware(SlowAPIMiddleware)

api = APIRouter(prefix="/api")


@api.get("/health")
def health():
    return {"status": "ok"}


api.include_router(cards.router)
api.include_router(auth.router)
api.include_router(admin.router)
app.include_router(api)

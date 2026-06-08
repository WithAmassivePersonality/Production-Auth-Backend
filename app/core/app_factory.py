from fastapi import FastAPI

from app.routes.auth import router as auth_router
from slowapi.middleware import SlowAPIMiddleware
from app.core.limiter import limiter

def create_app() -> FastAPI:
    app = FastAPI()

    app.state.limiter = limiter
    app.add_middleware(SlowAPIMiddleware)

    app.include_router(auth_router)

    return app
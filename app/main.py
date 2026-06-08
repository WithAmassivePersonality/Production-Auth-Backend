from fastapi import FastAPI
from app.database import Base, engine
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.middleware.logging import log_requests
from app.models.email_verification_token import EmailVerificationToken

from app.routes.auth import router as auth_router

from slowapi.middleware import SlowAPIMiddleware
from app.core.limiter import limiter
from app.core.app_factory import create_app
from app.core.exceptions import AppException
from app.core.handlers import app_exception_handler

app = create_app()


app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

app.middleware("http")(log_requests)
app.add_exception_handler(AppException, app_exception_handler)
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "Backend is running!"}
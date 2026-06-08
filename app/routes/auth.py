from fastapi import APIRouter, Depends, Query, BackgroundTasks
from sqlalchemy.orm import Session


from app.database import (get_db)
from app.schemas.user import (UserCreate, MessageResponse, UserLogin, TokenResponse, RefreshTokenRequest, 
                              ForgotPasswordRequest, ResetPasswordRequest)
from app.services.auth_services import (register_user, login_user, refresh_access_token, logout_user, 
                                        verify_user_email, reset_password, request_password_reset, verify_password_token)
from app.auth.dependencies import (get_current_user, require_role)
from app.models.user import User
from app.auth.jwt_handler import verify_access_token
from app.services.user_services import get_current_user_profile, get_admin_dashboard
from app.schemas.response import APIResponse
from app.services.email_services import send_email


from fastapi import Request
from app.core.limiter import limiter

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=MessageResponse)
def register(user_data: UserCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    return register_user(db, user_data.email, user_data.password, background_tasks)


@router.post("/login", response_model=APIResponse)
@limiter.limit("5/minute")
def login(request: Request, user_data: UserLogin, db: Session = Depends(get_db)):
    return login_user(db, user_data.email, user_data.password)

@router.get("/me", response_model=APIResponse)
def get_me(current_user = Depends(get_current_user)):
    return get_current_user_profile(current_user)

@router.post("/refresh", response_model=TokenResponse)
def refresh_token(token_data: RefreshTokenRequest, db: Session = Depends(get_db)):
    return refresh_access_token(db, token_data.refresh_token)

@router.post("/logout", response_model=MessageResponse)
def logout(token_data: RefreshTokenRequest, db: Session = Depends(get_db)):
    return logout_user(db, token_data.refresh_token)

@router.get("/admin")
def admin_dashboard(current_user = Depends(require_role(["admin"]))):
    return get_admin_dashboard(current_user)

@router.get("/verify-email")
def verify_email(token:str, db: Session = Depends(get_db)):
    return verify_user_email(db, token)

@router.post("/forgot-password")
def forgot_password(request: ForgotPasswordRequest, background_tasks:BackgroundTasks, db:Session = Depends(get_db)):
    return request_password_reset(db,request.email, background_tasks)

@router.get("/reset-password",response_model=MessageResponse)
def validate_reset_token(token:str, db: Session = Depends(get_db)):
    return verify_password_token(db,token)

@router.post("/reset-password", response_model=MessageResponse)
def reset_password_route(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    return reset_password(db, request.token,request.new_password)

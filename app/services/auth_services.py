from sqlalchemy.orm import Session
from fastapi import HTTPException, status, BackgroundTasks

from app.repositories.user_repositories import get_user_by_email, create_user
from app.repositories.refresh_token_repositories import create_refresh_token as save_refresh_token
from app.auth.password_handler import (hash_password, verify_password)
from app.auth.jwt_handler import (create_access_token, create_refresh_token, verify_access_token, 
                                  create_email_verification_token, create_password_reset_token)
from app.repositories.refresh_token_repositories import get_refresh_token, delete_refresh_token
from app.repositories.email_verification_repositories import (create_verification_token, get_verification_token, 
                                                              delete_verification_token)
from app.repositories.password_reset_repositories import (create_reset_token,get_reset_token, delete_reset_token)
from app.services.email_services import (send_verification_email,send_password_reset_email)
from app.utils.responses import success_response, error_response
from app.auth.password_handler import hash_password
from app.core.exceptions import AppException

def invalid_creds_error():
    raise AppException(message= "Invalid Credentials", status_code=401, error_code="INVALID_CREDENTIALS")

def email_notverify_error():
    raise AppException(message="Email not verified", status_code=401, error_code="EMAIL_NOT_VERIFIED")

def invalid_token_error():
    raise AppException(message="Invalid Token", status_code=400, error_code="INVALID_TOKEN")

def email_exist_error():
    raise AppException(message="Email already registered", status_code=400, error_code="EMAIL_ALREADY_EXISTS")

def register_user(db: Session, email: str, password: str, background_tasks: BackgroundTasks):
    existing_user = get_user_by_email(db, email)

    if existing_user:
        email_exist_error()
    
    hashed_password = hash_password(password)

    user = create_user(db, email, hashed_password)

    verification_token = create_email_verification_token({"sub": user.email})

    create_verification_token(db, verification_token, user.id)

    background_tasks.add_task(
        send_verification_email, 
        user.email, 
        verification_token
    )
    
    db.commit()
    db.refresh(user)

    return success_response(
        
        message="User created. Please verify your email."
    )



def login_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)

    if not user:
        invalid_creds_error()
    
    valid_password = verify_password(password, user.hashed_password)

    if not valid_password:
        invalid_creds_error()
    
    if not user.is_verified:
        email_notverify_error()
    
    access_token = create_access_token({"sub": user.email})

    refresh_token = create_refresh_token({"sub": user.email})

    save_refresh_token(db, refresh_token, user.id)

    db.commit()
    return success_response(
        message=("Login successful"),
        data={
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }
    )


def refresh_access_token(db: Session, refresh_token: str):
    stored_token = get_refresh_token(db, refresh_token)

    if not stored_token:
        invalid_token_error()
    
    payload = verify_access_token(refresh_token)

    if payload is None:
        invalid_token_error()
    
    email = payload.get("sub")

    new_access_token = create_access_token({"sub": email})
    
    db.commit()
    return success_response (
        message="Refresh Token",
        data={
        "access_token": new_access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
        }
    )
        
            

def logout_user(db: Session, refresh_token: str):
    delete_refresh_token(db, refresh_token)
    db.commit()
    return success_response(
        message="Logout Successfully."
    )

def verify_user_email(db: Session, token: str):
    stored_token = get_verification_token(db, token)
    
    if not stored_token:
        invalid_token_error()
    
    
    payload = verify_access_token(token)

    if not payload:
        invalid_token_error()
    
    email = payload.get("sub")

    user = get_user_by_email(db, email)

    print("BEFORE UPDATE", user.id, user.email, user.is_verified)
    if not user:
        invalid_creds_error()
    
    user.is_verified = True
    print("AFTER UPDATE", user.id, user.email, user.is_verified)


    delete_verification_token(db, stored_token)
    
    db.commit()
    db.refresh(user)
    return success_response(
        message="Email verify sucessfully"
    )

def request_password_reset(db: Session, email:str, background_taks: BackgroundTasks):
    user = get_user_by_email(db,email)

    if not user:
        return success_response (
            message="If the email exists, reset instruction were sent."
        )
    token = create_password_reset_token({"sub": user.email})
    
    create_reset_token(db, token, user.id)

    background_taks.add_task(send_password_reset_email, user.email, token)
    
    db.commit()
    db.refresh(user)
    return success_response(
        message= "If the email exists, reset instruction were sent."
    )
def verify_password_token(db:Session, token:str):
    payload = verify_access_token(token)

    if not payload:
        invalid_token_error()
    
    return success_response(
        message="Token valid"
    )
def reset_password(db: Session, token:str, new_password:str):
    stored_token = get_reset_token(db, token)

    if not stored_token:
        invalid_token_error()
    
    payload = verify_access_token(token)

    if not payload:
        invalid_token_error()
    
    email = payload.get("sub")

    user = get_user_by_email(db, email)

    if not user:
        invalid_creds_error()
    
    user.hashed_password = hash_password(new_password)

    delete_reset_token(db, stored_token)
    db.commit()
    db.refresh(user)


    return success_response(
        message="Password reset successful"
    )


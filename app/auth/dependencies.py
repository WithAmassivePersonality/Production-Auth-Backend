from fastapi import (Depends, HTTPException, status)

from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from app.database import get_db

from app.auth.jwt_handler import (verify_access_token)

from app.repositories.user_repositories import (get_user_by_email)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = verify_access_token(token)


    if payload is None:
        raise HTTPException(status_code = status.HTTP_401_UNAUTHORIZED, detail = "Invalid token")
    
    email = payload.get("sub")

    user= get_user_by_email(db, email)

    if user is None:
        raise HTTPException(status_code = status.HTTP_401_UNAUTHORIZED, detail="User not found")
    
    return user

def require_role(allowed_roles: list):
    def role_checker(current_user = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(status_code = status.HTTP_403_FORBIDDEN, detail = "Insufficient permissions")
        return current_user
    return role_checker
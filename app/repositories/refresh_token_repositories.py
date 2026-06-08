from sqlalchemy.orm import Session
from app.models.refresh_token import RefreshToken


def create_refresh_token(db: Session, token: str, user_id: int):
    refresh_token = RefreshToken(token=token, user_id=user_id)
    db.add(refresh_token)
    return refresh_token


def get_refresh_token(db: Session, token: str):
    return db.query(RefreshToken).filter(RefreshToken.token == token).first()


def delete_refresh_token(db: Session, token: str):
    refresh_token = get_refresh_token(db, token)

    if refresh_token:
        db.delete(refresh_token)
        
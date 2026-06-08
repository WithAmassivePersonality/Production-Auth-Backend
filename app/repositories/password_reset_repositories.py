from sqlalchemy.orm import Session

from app.models.password_reset_token import PasswordResetToken
from app.models.user import User


def create_reset_token(db:Session, token:str, user_id:int):
    reset_token = PasswordResetToken(token=token, user_id=user_id)
    db.add(reset_token)
    return 

def get_reset_token(db:Session, token:str):
    return(db.query(PasswordResetToken).filter(PasswordResetToken.token==token).first())


def delete_reset_token(db:Session, reset_token: PasswordResetToken):
    if reset_token:
        db.delete(reset_token)
    
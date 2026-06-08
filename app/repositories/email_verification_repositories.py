from sqlalchemy.orm import Session
from app.models.email_verification_token import EmailVerificationToken

from app.models.user import User

def create_verification_token(db: Session, token: str, user_id: int):
    verification_token = (EmailVerificationToken(token=token, user_id = user_id))

    db.add(verification_token)
    db.commit()
    db.refresh(verification_token)

    return verification_token

def get_verification_token(db: Session, token: str):
    return db.query(EmailVerificationToken).filter(EmailVerificationToken.token==token).first()


def delete_verification_token(db: Session, verification_token: EmailVerificationToken):
    if verification_token:
        db.delete(verification_token)
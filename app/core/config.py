from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str

    SECRET_KEY: str
    ALGORITHM: str

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES: int = 30
    PASSWORD_RESET_TOKEN_MINUTES: int = 15

    EMAIL_HOST: str
    EMAIL_PORT: int = 587

    EMAIL_USER: str
    EMAIL_PASSWORD: str
    
    EMAIL_FROM: str
    BACKEND_URL: str

    class Config:
        env_file = ".env"
    
settings = Settings()
"""Application configuration. All secrets come from environment variables."""
import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()

DEV_SECRET = "dev-only-change-me"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", DEV_SECRET)
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", DEV_SECRET)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)
    # MySQL in real use (see .env.example); SQLite fallback keeps local dev/tests easy.
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///studysync_dev.sqlite3")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-secret-key-that-is-long-enough-for-hs256"

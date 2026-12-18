import os

from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "")
if len(SECRET_KEY.encode()) < 32:
    raise RuntimeError("Set SECRET_KEY to at least 32 random bytes")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./studentgpt.db").replace(
    "postgres://", "postgresql://", 1
)
ORIGINS = [
    url.strip().rstrip("/")
    for url in os.getenv("CORS_ORIGINS", "https://studentgpt-phi.vercel.app").split(",")
]
if "*" in ORIGINS:
    raise RuntimeError("Use explicit CORS origins")

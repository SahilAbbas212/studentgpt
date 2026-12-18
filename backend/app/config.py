import os

from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "")
if len(SECRET_KEY.encode()) < 32:
    raise RuntimeError("Set SECRET_KEY to at least 32 random bytes")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./studentgpt.db")
if os.getenv("RENDER_SERVICE_ID") and (
    not DATABASE_URL or DATABASE_URL.startswith("sqlite")
):
    raise RuntimeError("Render requires a verified durable DATABASE_URL before startup")

ORIGINS = [
    url.strip().rstrip("/")
    for url in os.getenv(
        "CORS_ORIGINS", os.getenv("FRONTEND_URL", "https://studentgpt-phi.vercel.app")
    ).split(",")
]
if "*" in ORIGINS:
    raise RuntimeError("Use explicit CORS origins")

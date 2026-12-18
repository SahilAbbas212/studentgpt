import hmac
import html
import logging
import os
import secrets
import smtplib
import ssl
import time
from datetime import timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError as JWTError
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import Session

from app.config import SECRET_KEY
from app.database import Base, get_db
from app.limits import throttle
from app.models.user import User
from app.services.gmail import send_message
from app.utils.time import utc_now

router = APIRouter()

ALGORITHM = "HS256"
logger = logging.getLogger(__name__)
security = HTTPBearer()

# ─── OTP Table ───────────────────────────────────────────────────────────────


class OTPRecord(Base):
    __tablename__ = "otp_records"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    name = Column(String)
    password = Column(String)
    otp = Column(String)
    expires_at = Column(DateTime)


# ─── Pydantic Schemas ────────────────────────────────────────────────────────


class SendOTPRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100, pattern=r"\S")
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def strong_password(cls, value):
        if not 8 <= len(value.strip()) <= 50 or len(value.strip().encode()) > 72:
            raise ValueError("Use 8–50 characters, up to 72 UTF-8 bytes")
        return value


class VerifyOTPRequest(BaseModel):
    email: str
    otp: str = Field(pattern=r"^[0-9]{6}$")


class LoginRequest(BaseModel):
    email: str
    password: str


# ─── Helpers ─────────────────────────────────────────────────────────────────


def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.strip()[:50].encode("utf-8")[:72], bcrypt.gensalt()
    ).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(
            password.strip()[:50].encode("utf-8")[:72], hashed.encode("utf-8")
        )
    except Exception:
        logger.warning("Authentication service event")
        return False


def create_token(data: dict):
    return jwt.encode(
        {**data, "exp": int(time.time()) + 43200},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


def generate_otp() -> str:
    return f"{secrets.randbelow(1000000):06d}"


def digest(email, otp):
    return hmac.digest(SECRET_KEY.encode(), f"{email}:{otp}".encode(), "sha256").hex()


def send_otp_email(to_email: str, name: str, otp: str):
    EMAIL_USER = os.getenv("EMAIL_USER")
    EMAIL_PASS = os.getenv("EMAIL_PASS")

    use_https = bool(os.getenv("GMAIL_REFRESH_TOKEN") or os.getenv("RENDER_SERVICE_ID"))
    if not EMAIL_USER or (not use_https and not EMAIL_PASS):
        logger.error("Missing email configuration")
        raise HTTPException(status_code=503, detail="Email service not configured")

    subject = "StudentGPT — Your Verification Code"
    html_body = f"""
    <div style="font-family:Arial,sans-serif;max-width:480px;margin:auto;
                background:#0f172a;color:#e2e8f0;padding:32px;border-radius:12px;">
      <h2 style="color:#38bdf8;margin-bottom:4px;">StudentGPT</h2>
      <p style="color:#94a3b8;margin-top:0;">AI Powered Academic OS</p>
      <hr style="border-color:#1e293b;"/>
      <p>Hi <strong>{html.escape(name)}</strong>,</p>
      <p>Use the code below to verify your email. It expires in <strong>10 minutes</strong>.</p>
      <div style="text-align:center;margin:32px 0;">
        <span style="font-size:40px;font-weight:bold;letter-spacing:12px;
                     color:#a78bfa;background:#1e293b;padding:16px 28px;
                     border-radius:10px;">{otp}</span>
      </div>
      <p style="color:#64748b;font-size:13px;">
        If you didn't request this, you can safely ignore this email.
      </p>
    </div>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html"))

    if use_https:
        return send_message(msg)

    try:
        with smtplib.SMTP_SSL(
            "smtp.gmail.com", 465, timeout=12, context=ssl.create_default_context()
        ) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, to_email, msg.as_string())
    except Exception:
        logger.warning("Authentication service event")
        raise HTTPException(
            status_code=503, detail="Email unavailable. Please retry later."
        )


# ─── get_current_user ────────────────────────────────────────────────────────


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["exp"]}
        )
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


# ─── Routes ──────────────────────────────────────────────────────────────────


@router.post("/send-otp")
def send_otp(request: Request, data: SendOTPRequest, db: Session = Depends(get_db)):
    throttle("send_otp-ip", request.client.host if request.client else "unknown", 60)
    throttle("send_otp", data.email.strip().lower(), 1)
    email = data.email.strip().lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    db.query(OTPRecord).filter(OTPRecord.email == email).delete()

    otp = generate_otp()
    expires = utc_now() + timedelta(minutes=10)

    record = OTPRecord(
        email=email,
        name=data.name.strip(),
        password=hash_password(data.password),
        otp=digest(email, otp),
        expires_at=expires,
    )
    db.add(record)
    send_otp_email(email, data.name.strip(), otp)
    db.commit()
    return {"message": "OTP sent to your email"}


@router.post("/verify-otp")
def verify_otp(request: Request, data: VerifyOTPRequest, db: Session = Depends(get_db)):
    throttle("verify_otp-ip", request.client.host if request.client else "unknown", 60)
    throttle("verify_otp", data.email.strip().lower(), 6)
    email = data.email.strip().lower()

    record = db.query(OTPRecord).filter(OTPRecord.email == email).first()

    if not record:
        raise HTTPException(
            status_code=400, detail="No OTP found. Please register again."
        )

    if utc_now() > record.expires_at:
        db.delete(record)
        db.commit()
        raise HTTPException(
            status_code=400, detail="OTP expired. Please register again."
        )

    if not hmac.compare_digest(record.otp, digest(email, data.otp)):
        raise HTTPException(status_code=400, detail="Incorrect OTP. Please try again.")

    new_user = User(name=record.name, email=record.email, password=record.password)
    db.add(new_user)
    db.delete(record)
    db.commit()
    db.refresh(new_user)

    return {"message": "Email verified! Account created. You can now log in."}


@router.post("/login")
def login(request: Request, data: LoginRequest, db: Session = Depends(get_db)):
    throttle("login-ip", request.client.host if request.client else "unknown", 60)
    throttle("login", data.email.strip().lower(), 12)
    try:
        user = db.query(User).filter(User.email == data.email.strip().lower()).first()

        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if not verify_password(data.password, user.password):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        token = create_token({"user_id": user.id, "email": user.email})
        return {
            "token": token,
            "user": {"id": user.id, "name": user.name, "email": user.email},
        }

    except HTTPException:
        raise
    except Exception:
        logger.warning("Authentication service event")
        raise HTTPException(status_code=500, detail="Login unavailable")


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email}

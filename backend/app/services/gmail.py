"""Send through Gmail's HTTPS API on hosts that restrict outbound SMTP."""

import base64
import os
from email.message import Message

import httpx
from fastapi import HTTPException


def send_message(message: Message):
    credentials = {
        "client_id": os.getenv("GOOGLE_CLIENT_ID"),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
        "refresh_token": os.getenv("GMAIL_REFRESH_TOKEN"),
        "grant_type": "refresh_token",
    }
    if not all(credentials.values()):
        raise HTTPException(503, "Email service not configured")
    try:
        with httpx.Client(timeout=10, follow_redirects=False) as client:
            token = (
                client.post("https://oauth2.googleapis.com/token", data=credentials)
                .raise_for_status()
                .json()["access_token"]
            )
            result = client.post(
                "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
                headers={"Authorization": f"Bearer {token}"},
                json={
                    "raw": base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
                },
            ).raise_for_status()
            if not result.json().get("id"):
                raise ValueError
    except (httpx.HTTPError, KeyError, ValueError, TypeError, AttributeError):
        raise HTTPException(503, "Email unavailable. Please retry later.") from None

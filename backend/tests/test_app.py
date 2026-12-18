import json
import os
import secrets
import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import jwt
import pymupdf
import pytest
from docx import Document
from fastapi.testclient import TestClient

folder = tempfile.TemporaryDirectory()
os.environ.update(
    SECRET_KEY=secrets.token_hex(32),
    DATABASE_URL="sqlite:///" + str(Path(folder.name) / "test.db"),
    GROQ_API_KEY="",
    CORS_ORIGINS="http://localhost:4173",
)
import httpx
from fastapi import HTTPException
from groq import APITimeoutError, RateLimitError

from app.api import auth
from app.database import SessionLocal
from app.limits import throttle
from app.main import app

client = TestClient(app)


def register(email):
    payload = {"email": email, "password": "StrongPass123", "name": "Student"}
    with patch.object(auth, "send_otp_email") as send:
        assert client.post("/api/auth/send-otp", json=payload).status_code == 200
        code = send.call_args.args[-1]
        with SessionLocal() as db:
            record = db.query(auth.OTPRecord).filter_by(email=email).one()
            assert record.otp != code and record.password != payload["password"]
    otp = {"email": email, "otp": code}
    assert client.post("/api/auth/verify-otp", json=otp).status_code == 200
    assert client.post("/api/auth/verify-otp", json=otp).status_code == 400
    login = client.post("/api/auth/login", json=payload)
    assert login.status_code == 200
    return {"Authorization": "Bearer " + login.json()["token"]}


@pytest.fixture(scope="module")
def headers():
    return register("first@example.com")


def test_isolation(headers):
    other = register("second@example.com")
    assert (
        client.get("/api/auth/me", headers=headers).json()["email"]
        == "first@example.com"
    )
    plan = {
        "timetable": [
            dict(
                day="Monday",
                time="10 AM",
                subject="Physics",
                topic="Gravity",
                priority="High",
                completed=True,
            )
        ]
    }
    assert client.post("/api/timetable/save", json=plan, headers=headers).is_success
    assert client.get("/api/timetable/saved", headers=headers).json() == plan
    assert client.get("/api/timetable/saved", headers=other).json() == {
        "timetable": None
    }
    assert client.post(
        "/api/analytics/quiz-result", headers=headers, json=dict(score=4, total=5)
    ).is_success
    assert client.post(
        "/api/analytics/session-log",
        headers=headers,
        json=dict(page="Notes", duration_seconds=3600),
    ).is_success
    stats = client.get("/api/analytics/", headers=headers).json()
    assert stats["total_hours"] == 1 and stats["avg_score"] == 80
    assert client.get("/api/analytics/", headers=other).json()["total_quizzes"] == 0
    assert (
        client.post(
            "/api/analytics/quiz-result", headers=headers, json=dict(score=6, total=5)
        ).status_code
        == 422
    )


def test_sessions():
    for token in [
        "invalid",
        jwt.encode({"user_id": 1, "exp": 1}, auth.SECRET_KEY),
        jwt.encode({"user_id": 1}, auth.SECRET_KEY),
    ]:
        assert (
            client.get(
                "/api/analytics/", headers={"Authorization": "Bearer " + token}
            ).status_code
            == 401
        )
    assert client.post("/api/chat/", json={"question": "test"}).status_code == 401


def test_throttle():
    throttle("test", "student", 1)
    with pytest.raises(HTTPException) as exc:
        throttle("test", "student", 1)
    assert exc.value.status_code == 429


def test_cors():
    for origin, code in [("http://localhost:4173", 200), ("https://example.org", 400)]:
        assert (
            client.options(
                "/api/chat/",
                headers={
                    "Origin": origin,
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "authorization",
                },
            ).status_code
            == code
        )


def test_docs(headers):
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((60, 60), "Gravity")
        data = pdf.tobytes()
    stream = BytesIO()
    doc = Document()
    doc.add_paragraph("Gravity")
    doc.save(stream)
    for name, content in [("lesson.PDF", data), ("lesson.docx", stream.getvalue())]:
        assert (
            client.post(
                "/api/upload/", headers=headers, files={"file": (name, content)}
            ).json()["text"]
            == "Gravity"
        )


@pytest.mark.parametrize(
    "name,data,status",
    [
        ("a.txt", b" ", 400),
        ("a.exe", b"bad", 415),
        ("a.pdf", b"invalid", 400),
        ("a.docx", b"invalid", 400),
        ("a.txt", b"x" * (10 * 1024 * 1024 + 1), 413),
    ],
)
def test_invalid_docs(headers, name, data, status):
    assert (
        client.post(
            "/api/upload/", headers=headers, files={"file": (name, data)}
        ).status_code
        == status
    )


quiz = dict(text="Motion", difficulty="easy", count=1)
plan = dict(
    subjects=["Physics"],
    hours_per_day=1,
    goal="1 day",
    syllabus="",
    routine="morning",
    preferences=[],
)


@pytest.mark.parametrize(
    "path,body",
    [
        ("notes", {"text": "Motion"}),
        ("chat", {"question": "Motion?"}),
        ("quiz", quiz),
        ("flashcards", {"text": "Motion"}),
        ("timetable", plan),
    ],
)
def test_offline(headers, path, body):
    res = client.post(f"/api/{path}/", headers=headers, json=body)
    assert res.status_code == 503 and list(res.json()) == ["detail"]


@pytest.mark.parametrize(
    "path,body",
    [("quiz", quiz), ("flashcards", {"text": "Motion"}), ("timetable", plan)],
)
def test_invalid_output(headers, path, body):
    with patch(f"app.api.{path}.generate_notes", return_value="invalid"):
        assert (
            client.post(f"/api/{path}/", headers=headers, json=body).status_code == 502
        )


def test_provider_errors(headers):
    req = httpx.Request("POST", "https://example.org")
    with patch("app.ai.groq_service.client") as provider:
        for exc, code in [
            (
                RateLimitError(
                    "private", response=httpx.Response(429, request=req), body=None
                ),
                429,
            ),
            (APITimeoutError(request=req), 504),
        ]:
            provider.return_value.chat.completions.create.side_effect = exc
            res = client.post(
                "/api/chat/", headers=headers, json={"question": "Gravity?"}
            )
            assert res.status_code == code and "private" not in res.text


def test_quiz_contract(headers):
    result = [
        dict(
            question="1+1?",
            options=["1", "2", "3", "4"],
            answer="2",
            explanation="Addition",
        )
    ]
    with patch("app.api.quiz.generate_notes", return_value=json.dumps(result)):
        assert client.post("/api/quiz/", headers=headers, json=quiz).json() == {
            "quiz": result
        }


def test_card_contract(headers):
    cards = "\n".join(f"Q: Term {i}\nA: Definition {i}" for i in range(10))
    with patch("app.api.flashcards.generate_notes", return_value=cards):
        result = client.post(
            "/api/flashcards/", json={"text": "Vocabulary"}, headers=headers
        )
        assert len(result.json()["cards"]) == 10


def test_plan_contract(headers):
    day = dict(
        day="Day 1 (Monday)",
        time="16:00",
        subject="Physics",
        topic="Gravity",
        priority="High",
    )
    with patch("app.api.timetable.generate_notes", return_value=json.dumps([day])):
        result = client.post("/api/timetable/", json=plan, headers=headers)
        assert result.json()["timetable"][0]["topic"] == "Gravity"


def test_chat_preferences(headers):
    with patch("app.api.rag_chat.generate_notes", return_value="sample") as generate:
        response = client.post(
            "/api/chat/",
            json={"question": "Gravity?", "tone": "Socratic", "language": "French"},
            headers=headers,
        )
        assert response.json() == {"answer": "sample"}
        prompt = generate.call_args.args[0]
        assert "Socratic" in prompt and "French" in prompt


def test_notes_contract(headers):
    with patch("app.api.notes.generate_notes", return_value="sample"):
        result = client.post("/api/notes/", json={"text": "Motion"}, headers=headers)
        assert result.json() == {"notes": "sample"}


def test_render_email(monkeypatch):
    monkeypatch.setenv("RENDER_SERVICE_ID", "test")
    monkeypatch.setenv("EMAIL_USER", "sender@example.com")
    monkeypatch.setenv("EMAIL_PASS", "test-only")
    monkeypatch.delenv("GMAIL_REFRESH_TOKEN", raising=False)
    with patch("app.api.auth.smtplib.SMTP_SSL") as smtp:
        with pytest.raises(HTTPException) as failure:
            auth.send_otp_email("student@example.com", "Student", "123456")
        assert failure.value.status_code == 503
        smtp.assert_not_called()
    for key in ("GMAIL_REFRESH_TOKEN", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"):
        monkeypatch.setenv(key, "test-only")
    with patch("app.services.gmail.httpx.Client") as mock:
        post = mock.return_value.__enter__.return_value.post
        post.return_value.raise_for_status.return_value.json.side_effect = [
            {"access_token": "test-only"},
            {"id": "accepted"},
        ]
        auth.send_otp_email("student@example.com", "Student", "123456")
        assert post.call_count == 2
        assert post.call_args.args[0].startswith("https://gmail.googleapis.com/")
        post.side_effect = httpx.ConnectError("private")
        with pytest.raises(HTTPException) as failure:
            auth.send_otp_email("student@example.com", "Student", "123456")
        assert (
            failure.value.status_code == 503 and "private" not in failure.value.detail
        )


def test_postgres_driver():
    from app.database import driver_url

    for prefix in ("postgres://", "postgresql://"):
        assert (
            driver_url(prefix + "localhost/test")
            == "postgresql+psycopg2://localhost/test"
        )


def test_groq_default_model(monkeypatch):
    from app.ai import groq_service

    monkeypatch.delenv("GROQ_MODEL", raising=False)
    with patch.object(groq_service, "client") as provider:
        create = provider.return_value.chat.completions.create
        create.return_value.choices = []
        with pytest.raises(HTTPException):
            groq_service.generate_notes("test")
        assert create.call_args.kwargs["model"] == "openai/gpt-oss-20b"

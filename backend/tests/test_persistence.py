"""Exercise persistence across API processes using disposable databases only."""

import os
import secrets
import sqlite3
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient


def exercise(mode):
    from app.api import auth
    from app.main import app

    account = {"email": "restart@example.com", "password": os.environ["TEST_PASSWORD"]}
    with TestClient(app) as api:
        if mode == "write":
            mailbox = {}
            auth.send_otp_email = lambda email, name, code: mailbox.update(otp=code)
            assert api.post(
                "/api/auth/send-otp", json={**account, "name": "Test"}
            ).is_success
            assert api.post(
                "/api/auth/verify-otp", json={"email": account["email"], **mailbox}
            ).is_success
        result = api.post("/api/auth/login", json=account)
        assert result.is_success
        api.headers["Authorization"] = "Bearer " + result.json()["token"]
        task = dict(
            day="Tuesday",
            subject="Algebra",
            time="16:00",
            priority="High",
            topic="Matrices",
            completed=True,
        )
        if mode == "write":
            assert api.post(
                "/api/timetable/save", json={"timetable": [task]}
            ).is_success
            assert api.post(
                "/api/analytics/quiz-result", json={"score": 3, "total": 4}
            ).is_success
        assert api.get("/api/timetable/saved").json()["timetable"] == [task]
        assert api.get("/api/analytics/").json()["avg_score"] == 75


def run_api(url, mode):
    env = dict(
        os.environ,
        DATABASE_URL=url,
        PYTHONPATH=".",
        GROQ_API_KEY="",
        EMAIL_USER="",
        EMAIL_PASS="",
    )
    subprocess.run(
        [sys.executable, __file__, mode],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        check=True,
        timeout=45,
    )


def test_restart_and_restore(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", secrets.token_hex(32))
    monkeypatch.setenv("TEST_PASSWORD", secrets.token_hex(16))
    original = tmp_path / "original.db"
    restored = tmp_path / "restored.db"
    run_api(f"sqlite:///{original}", "write")
    run_api(f"sqlite:///{original}", "read")
    with sqlite3.connect(original) as source, sqlite3.connect(restored) as target:
        source.backup(target)
    run_api(f"sqlite:///{restored}", "read")


if __name__ == "__main__":
    exercise(sys.argv[1])


def test_render_rejects_ephemeral_storage(tmp_path):
    result = subprocess.run(
        [sys.executable, "-c", "import app.config"],
        cwd=Path(__file__).resolve().parents[1],
        env=dict(
            os.environ,
            SECRET_KEY=secrets.token_hex(32),
            RENDER_SERVICE_ID="test",
            DATABASE_URL=f"sqlite:///{tmp_path}/unsafe.db",
        ),
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode != 0 and "durable DATABASE_URL" in result.stderr

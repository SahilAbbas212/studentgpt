"""Run after building frontend with VITE_API_URL=http://127.0.0.1:18761/api."""

import os
import secrets
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path
from time import sleep
from urllib.request import urlopen

import uvicorn
from playwright.sync_api import expect, sync_playwright

url = "http://127.0.0.1:18762"
folder = tempfile.TemporaryDirectory()
os.environ.update(
    SECRET_KEY=secrets.token_hex(32),
    DATABASE_URL="sqlite:///" + folder.name + "/browser.db",
    CORS_ORIGINS=url,
    GROQ_API_KEY="",
)
from app.api import auth
from app.main import app

mailbox = {}
auth.send_otp_email = lambda email, name, otp: mailbox.update(code=otp)
server = uvicorn.Server(
    uvicorn.Config(app, host="127.0.0.1", port=18761, log_level="warning")
)
threading.Thread(target=server.run, daemon=True).start()
preview = subprocess.Popen(
    [
        "./node_modules/.bin/vite",
        "preview",
        "--host",
        "127.0.0.1",
        "--port",
        "18762",
        "--strictPort",
    ],
    cwd="../frontend",
)
out = Path(os.getenv("EVIDENCE", "../evidence"))
out.mkdir(exist_ok=True)
try:
    for attempt in range(60):
        try:
            if server.started and urlopen(url).status == 200:
                break
        except OSError:
            pass
        sleep(0.2)
    assert server.started and preview.poll() is None
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page()
        page.set_default_timeout(15000)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url + "/register")
        page.locator("input[type=text]").fill("Alex Morgan")
        page.locator("input[type=email]").fill("student@example.com")
        password = secrets.token_hex(12)
        page.locator("input[type=password]").fill(password)
        page.locator("button[type=submit]").click()
        page.locator("#otp-0").wait_for()
        for i, digit in enumerate(mailbox["code"]):
            page.locator("#otp-" + str(i)).fill(digit)
        page.locator("button[type=submit]").click()
        page.wait_for_url(url + "/login")
        page.locator("input[type=email]").fill("student@example.com")
        page.locator("input[type=password]").fill(password)
        page.locator("input[type=password]").press("Enter")
        page.wait_for_url(url + "/")
        print("PASS signup and login")
        for route in [
            "",
            "notes",
            "quiz",
            "flashcards",
            "chatbot",
            "analytics",
            "timetable",
            "settings",
            "pomodoro",
        ]:
            if route:
                page.goto(url + "/" + route)
            page.locator("main").wait_for()
            for width in [1366, 390]:
                page.set_viewport_size({"width": width, "height": 850})
                page.wait_for_timeout(850)
                assert page.evaluate("document.documentElement.scrollWidth") <= width
                page.screenshot(path=out / f"local{route}{width}.png")
            print("PASS", route or "dashboard", "desktop/mobile")
        page.get_by_placeholder("Complete Physics Revision...").fill("Review vectors")
        page.get_by_role("button", name="Start", exact=True).click()
        page.reload()
        expect(page.get_by_placeholder("Complete Physics Revision...")).to_have_value(
            "Review vectors"
        )
        page.get_by_role("button", name="Pause", exact=True).click()
        page.get_by_role("button", name="Reset", exact=True).click()
        page.get_by_label("Toggle theme").click()
        page.reload()
        page.locator("main").wait_for()
        assert not page.locator("html").evaluate("el=>el.classList.contains('dark')")
        page.get_by_label("Open navigation").click()
        page.get_by_role("link", name="Dashboard").click()
        page.wait_for_url(url + "/")
        page.get_by_text("Quick Actions").wait_for()
        page.wait_for_timeout(900)
        page.screenshot(path=out / "light.png")
        print("PASS timer, task, theme and mobile navigation")
        page.goto(url + "/timetable")
        page.get_by_label("Session subject").fill("Physics")
        page.get_by_label("Session topic").fill("Vectors")
        page.get_by_role("button", name="Add session").click()
        page.get_by_role("checkbox", name="Completed").check()
        with page.expect_response("**/api/timetable/save") as saved:
            page.get_by_role("button", name="Save Timetable").click()
        assert saved.value.status == 200
        page.reload()
        expect(page.get_by_role("checkbox", name="Completed")).to_be_checked()
        print("PASS manual session, completion and saved plan reload")
        page.goto(url + "/notes")
        page.locator("input[type=file]").set_input_files(
            {"name": "lesson.txt", "mimeType": "text/plain", "buffer": b"Velocity"}
        )
        expect(page.locator("textarea")).to_have_value("Velocity")
        page.reload()
        expect(page.locator("textarea")).to_have_value("Velocity")
        page.goto(url + "/chatbot")
        dialogs = []

        def dismiss(dialog):
            dialogs.append(dialog.message)
            dialog.dismiss()

        page.on("dialog", dismiss)
        page.locator("textarea").fill("What is gravity?")
        with page.expect_response("**/api/chat/") as response:
            page.locator("textarea").press("Enter")
        assert response.value.status == 503
        expect(page.locator("textarea")).to_have_value("What is gravity?")
        assert dialogs and "not configured" in dialogs[0]
        page.get_by_label("Open navigation").click()
        page.get_by_role("button", name="Logout").click()
        page.wait_for_url(url + "/login")
        page.goto(url + "/notes")
        page.wait_for_url(url + "/login")
        assert not errors, errors
        print(
            "PASS upload, draft reload, AI unavailable, logout, protected redirect, no uncaught page errors"
        )
finally:
    server.should_exit = True
    preview.terminate()
    preview.wait()

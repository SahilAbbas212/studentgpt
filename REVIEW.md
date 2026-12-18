# StudentGPT engineering review

**Release decision — hold production.** [Draft PR #1](https://github.com/SahilAbbas212/studentgpt/pull/1) targets main. Initial [GitHub Actions verification](https://github.com/SahilAbbas212/studentgpt/actions/runs/50327026342) passed. No merge, deployment, infrastructure change or purchase was made.

The source baseline is b518a55. The privacy-safe commit 881b865 has the same tree and parent as the preserved local 17a9d8d. Further release checks and fixes follow on review/reliability.

## Follow-up production checks

- Render reports the Free Python service studentgpt-backend running cbe81a7 with automatic deployment from main. The backend code matches the baseline. A cold GET timed out at 100 seconds and a preflight at 45 seconds. Logs recorded startup. A warm GET returned 200 in 0.51 seconds and OPTIONS allowed the public frontend. Cold-start reliability remains unresolved.
- The deployed database code ignores DATABASE_URL and opens local SQLite. [Render Free storage is ephemeral](https://render.com/docs/free). No Render Postgres instance was listed. A DATABASE_URL key exists but its target and records were not inspected. The branch refuses SQLite on Render. Before any change, safeguard any surviving records and verify a restored copy against the intended durable database. Never assume an empty database means there were no users.
- Isolated SQLite and PostgreSQL each retained login, completed tasks and quiz statistics after process restart and backup restoration. PostgreSQL was also stopped and restarted locally. The test exposed a missing driver under SQLAlchemy 2.1. The branch now selects the installed psycopg2 driver. No production restart was attempted.
- A real synthetic chat request returned HTTP 500. Render logged Groq 404 model_not_found. [Groq retired the default model for Free and Developer tiers](https://console.groq.com/docs/deprecations). The branch uses the recommended openai/gpt-oss-20b via Groq. Test the replacement with authorized nonproduction credentials before release.
- One authorized signup delivery request timed out. The deployed handler can write an expiring verification record before sending. No account verification was submitted. Render Free blocks outbound SMTP port 465. The branch uses Gmail HTTPS on Render with EMAIL_USER, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET and GMAIL_REFRESH_TOKEN from a send-only Gmail OAuth grant for the sender. Confirm the sender, consent and receipt in a controlled inbox. The mocked API check cannot prove delivery. Never commit or paste credentials.

## Live observations before edits

The README points to https://studentgpt-phi.vercel.app. Its HTML referenced the same index-BvHlwLt2.js filename as the baseline build. Login and registration rendered in Chromium at 1366×850 and 390×850. The public run recorded no JavaScript exceptions or console errors after allowing the cloud browser's untrusted certificate chain for this read-only test. This does not establish certificate health. No live credentials were entered.

The configured API at https://studentgpt-backend.onrender.com/ returned no application response within 10 seconds or on a separate 90-second request. Those timeouts cannot identify the root cause. The connected Vercel team did not list StudentGPT. Render logs, current environment variables and storage were unavailable. Production CORS, OTP, model calls and authenticated screens remain unverified. The code findings below are independent of that outage.

## Findings and changes

| Priority | Evidence and impact | Change and verification |
| --- | --- | --- |
| Critical | Analytics used user 1 when token parsing failed. Signing secrets were embedded and issued tokens lacked expiry. Protected pages only checked token presence. | Shared database-backed bearer check, required random secret, 12-hour expiry, session verification and 401 cleanup. Two test accounts could not see each other's results or timetable. Invalid and expired tokens were rejected. Historical rows attributed to user 1 need owner review. No historical records were reassigned. |
| Critical | Uploads used the supplied filename as a disk path and read unlimited data. Errors leaked internal details. | Private temporary directory, fixed filenames, cleanup, authenticated requests, 10 MiB file cap, Office archive limits, 500-page PDF cap, readable-text checks and sanitized errors. Real PDF and DOCX fixtures passed. Corrupt, empty, unsupported and oversized files failed as expected. Ingress limits are still needed before multipart parsing. |
| High | Signup stored readable verification codes and used a predictable random source. Raw backend errors could reach the UI. | Cryptographic codes, keyed digests, expiry and single use, per-worker throttling, input checks, escaped email HTML, SMTP timeout and certificate checks. Existing bcrypt hashes retain legacy verification. New passwords require 8–50 characters within 72 bytes. SMTP was intercepted during tests. |
| High | Eager Groq setup could prevent startup without a key. Blocking calls ran in async handlers. Quiz and planner exceptions produced invented content. Chat recorded failures as answers. | Lazy server-only client, timeouts, authenticated generation, explicit 429/502/503/504 responses, output validation and retryable UI. Chat keeps the question. Structural tests used isolated fixtures for success, missing configuration, malformed output, provider limits and timeout. No model-generated content was verified live. |
| High | Database URL was ignored, SQLite used a relative path, CORS allowed all origins with credentials and clients had a fixed API URL. Render YAML, Dockerfile and root Compose file were empty. | Configurable URL and explicit origin list, pool health checks, configurable client URL and timeout. SQLite default stays compatible locally. Allowed and denied preflights passed. Empty infrastructure files were left inactive until the existing hosting arrangement is known. |
| High | Logout cleared the browser origin, while drafts and settings shared keys across users. | Account-scoped settings, theme, chat, study drafts, quiz, card progress and timer. Logout removes authentication only. Old unscoped drafts remain untouched and are not imported automatically because ownership is unknown. Timetables and analytics persist on the server. Local state stays on this device and is accessible to anyone with browser storage access. |
| Medium | Planner, Pomodoro, login and settings displayed fixed metrics, usage claims or unsupported provider and encryption status. A dormant notes model wrote invented activity at import. | Removed unsupported claims and fixed activity writes. Display plan counts and actual timer progress. Added manual study sessions and saved completion state. Browser tests verified completion across reload. |
| Medium | Mobile layout always mounted the wide sidebar. Idle timer covered shortcuts. All routes loaded up front. | Mobile drawer, running timer only, route-level code splitting, on-demand PDF libraries. Theme change and navigation passed. Entry JS fell from 1,610.59 kB to about 251 kB before compression. This measures one entry chunk, not total route transfer or a benchmark of perceived latency. |
| Medium | Original frontend audit reported 31 findings including one critical. Python dependencies included large unused integrations and lacked reproducible direct versions. | Updated Vite and Router, pinned a patched selector parser, removed unused imports and dependencies, pinned backend runtime packages. Clean npm audit and pip-audit reported no known vulnerabilities at test time. This is not a security guarantee. |

## Test evidence

The evidence archive contains the baseline and final audits, build output, pytest and Chromium logs, four public screenshots, eighteen local route screenshots and a light-mode screenshot. Local views use a synthetic account and temporary SQLite database. Each authenticated route was checked at 1366 and 390 pixels with no document-level horizontal overflow or uncaught page exception. These checks do not guarantee every control fits every screen.

The original 24 backend tests include email-code enrollment and replay, login, session and score validation, account separation, CORS, file extraction and failure cases, throttling, provider failures and all five generation contracts. The browser flow covers signup, login, dashboard, notes, quiz, flashcards, chat, analytics, timetable, settings, Pomodoro, manual task completion and reload, timer controls, theme persistence, file import, draft reload, unavailable AI, logout and protected redirect. It does not grade model accuracy, test a production mailbox or verify all export and notification paths.

Run from the repository root in a fresh Python 3.12 virtual environment with Node 24.

```bash
python -m pip install -r backend/requirements.txt -r backend/requirements-test.txt
python -m pip check
python -m playwright install --with-deps chromium
(cd backend && python -m pytest -q)
(cd frontend && npm ci && npm audit && VITE_API_URL=http://127.0.0.1:18761/api npm run build)
(cd backend && PYTHONPATH=. python tests/browser.py)
pip-audit -r backend/requirements.txt
(cd frontend && npm run build)
```

GitHub Actions runs verification and packages screenshots and a production-mode frontend build for review. It has read-only repository permissions and no deployment step. Existing hosting integrations remain unchanged.

## Release checks requiring hosting access

1. Inspect the current Render start command, service logs, platform health and storage mount. Verify the working directory and back up the actual database before any restart or environment change. A path on ephemeral storage can lose users. A different DATABASE_URL can make existing records appear missing. Compare user counts and sample record ownership in an isolated restore before considering migration.
2. Confirm the API starts from backend with Python 3.12, requirements.txt and `uvicorn app.main:app --host 0.0.0.0 --port "$PORT"`. Configure a new server-only SECRET_KEY with at least 32 random bytes. Older tokens and outstanding codes will require login or reissue. Set CORS_ORIGINS to exact approved frontend origins. Verify API TLS and allowed and denied preflights.
3. Confirm the frontend root is frontend, Node 24, build command npm run build and output dist. Set VITE_API_URL to the verified API base ending in /api. Never ship secrets in VITE variables. Coordinate client and server releases because older clients lack the new authentication and card contract.
4. On an approved staging target, confirm the Gmail API OAuth grant and HTTPS delivery, OTP delivery, configured Groq model access, real notes, cards, chat, quiz correctness and feasible timetables. Test clean sign-in after restart. No provider failover sends documents to another vendor.
5. Verify ingress body and shared rate limits, database backups, multi-worker behavior and monitoring before public promotion. Obtain explicit approval before any production action.

## Remaining limitations

The frontend stores bearer sessions and drafts in browser storage. Account scoping prevents accidental cross-account display and does not encrypt them. The activity tracker measures time on a page and can miss abrupt closes. Quizzes default to General, so subject analytics depend on supplied labels. Reminders depend on an open browser and permissions. The timer and study drafts do not sync across devices. Settings for chat tone, length and language are prompt preferences.

Only the first 5,000 characters feed document generation. Scanned PDFs require OCR elsewhere. Complex tables, slides, very long quizzes and multi-week plans need more coverage. Model output validation cannot guarantee factual accuracy or schedule feasibility. Dormant Gemini, vector search and embedding modules are outside the active route graph and their optional SDKs are excluded from the runtime. No end-to-end streaming, adaptive model or cross-provider retrieval is claimed.

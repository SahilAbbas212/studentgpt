<div align="center">
  <h1>🚀 StudentGPT</h1>
  <p><strong>AI-Powered Academic Operating System</strong></p>

  <a href="https://studentgpt-phi.vercel.app/"><strong>🌐 Live Demo: studentgpt-phi.vercel.app</strong></a><br/><br/>

  <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white" alt="Tailwind" />
</div>

<br/>

StudentGPT combines document processing, AI-assisted practice, study planning and time tracking. See the [engineering review](REVIEW.md) for test evidence, current limits and release checks.

<table>
  <tr>
    <td align="center"><b>Light Mode Dashboard</b><br/><img width="540" alt="Dashboard" src="https://github.com/user-attachments/assets/babb0446-d113-48c3-b5b3-054eb6918303" /></td>
    <td align="center"><b>AI Study Planner</b><br/><img width="540" alt="Planner" src="https://github.com/user-attachments/assets/3a86114a-6c75-44ee-8bec-52352f779074" /></td>
    <td align="center"><b>Focus & Pomodoro</b><br/><img width="540" alt="Pomodoro" src="https://github.com/user-attachments/assets/e1bc5c9d-718f-4da3-9b51-42ff77ece80a" /></td>
  </tr>
  <tr>
    <td align="center"><b>Smart Notes</b><br/><img width="540" alt="Notes" src="https://github.com/user-attachments/assets/9ebc940e-c347-4d33-a404-a072f821c110" /></td>
    <td align="center"><b>AI Flashcards</b><br/><img width="540" alt="Flashcards" src="https://github.com/user-attachments/assets/9fbaa772-47b7-48f3-a508-da6edb4e5db0" /></td>
    <td align="center"><b>Quiz Generator</b><br/><img width="540" alt="Quiz" src="https://github.com/user-attachments/assets/c77e8ddb-de12-44db-9946-e6cd21291bea" /></td>
  </tr>
  <tr>
    <td align="center"><b>Study Chatbot</b><br/><img width="540" alt="Chatbot" src="https://github.com/user-attachments/assets/a8493d86-fcfb-4567-8180-4d7ac1f7f0b0" /></td>
    <td align="center"><b>Performance Analytics</b><br/><img width="540" alt="Analytics" src="https://github.com/user-attachments/assets/cf7d9422-5165-49f2-88fc-36b345a65505" /></td>
    <td align="center"><b>System Settings</b><br/><img width="540" alt="Settings" src="https://github.com/user-attachments/assets/de754813-42c6-4d31-80e2-14c4f34a1a16" /></td>
  </tr>
</table>
## 🚀 Key Features

*   **AI Smart Notes:** Instantly transform PDF, DOCX, or pasted text into highly structured, premium study notes.
*   **AI Quiz & Flashcard Generator:** Automatically generate interactive MCQs and digital flashcards from your study materials to test your knowledge.
*   **Study Chatbot:** Get instant, detailed academic answers, language translations, and concept breakdowns directly from the built-in AI assistant.
*   **Performance Analytics:** View recorded study time, weekly activity and quiz scores.
*   **AI Study Planner & Pomodoro:** Automatically schedule study routines based on your free time, track daily goals, and maintain focus with an integrated 25-minute Pomodoro timer.
*   **Deep Customization:** Fully responsive mobile and desktop design featuring Dark Mode, customizable accent themes, and tailored AI response settings.

## 🛠️ Tech Stack

*   **Frontend:** React, Tailwind CSS, Vercel
*   **Backend / AI:** FastAPI, Python
*   **Deployment:** Vercel (Frontend), Hosted API (Backend)

## Local setup

Use Python 3.12 and Node 24. Start with a separate development database. Run the API from the backend directory so the SQLite path is predictable.

```bash
git clone https://github.com/SahilAbbas212/studentgpt.git
cd studentgpt/backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SECRET_KEY="$(openssl rand -hex 32)"
export CORS_ORIGINS=http://localhost:5173
uvicorn app.main:app --port 8000
```

For repeat sessions use a stable random SECRET_KEY in backend/.env. See backend/.env.example for the other server settings. For local development Gmail SMTP needs EMAIL_USER and an app password in EMAIL_PASS for real signups. Render Free blocks SMTP. Configure EMAIL_USER and the Gmail API variables in backend/.env.example for HTTPS delivery there. Render also requires a verified durable database URL. Generation requires GROQ_API_KEY. Never put provider credentials in frontend variables.

In another terminal, run these commands from the repository root.

```bash
cd frontend
npm ci
VITE_API_URL=http://127.0.0.1:8000/api npm run dev -- --host localhost --port 5173 --strictPort
```

Visit http://localhost:5173. To run the isolated verification suite without SMTP or AI credentials, follow [REVIEW.md](REVIEW.md).

from collections import defaultdict
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.database import Base, get_db
from app.utils.time import utc_now

router = APIRouter()


# ─── DB MODELS ────────────────────────────────────
class QuizResult(Base):
    __tablename__ = "quiz_results"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    subject = Column(String, default="General")
    score = Column(Integer)
    total = Column(Integer)
    percentage = Column(Float)
    created_at = Column(DateTime, default=utc_now)


class SessionLog(Base):
    __tablename__ = "session_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    page = Column(String)
    duration_seconds = Column(Integer)
    created_at = Column(DateTime, default=utc_now)


# ─── REQUEST MODELS ───────────────────────────────
class QuizResultRequest(BaseModel):
    subject: str = "General"
    score: int
    total: int


class SessionLogRequest(BaseModel):
    page: str
    duration_seconds: int = Field(gt=0, le=86400)


# ─── SAVE QUIZ RESULT ─────────────────────────────
@router.post("/quiz-result")
def save_quiz_result(
    data: QuizResultRequest,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if not 0 <= data.score <= data.total or not 1 <= data.total <= 50:
        raise HTTPException(422, "Invalid score")
    percentage = round((data.score / data.total) * 100) if data.total > 0 else 0
    result = QuizResult(
        user_id=user.id,
        subject=data.subject,
        score=data.score,
        total=data.total,
        percentage=percentage,
    )
    db.add(result)
    db.commit()
    return {"message": "Quiz result saved"}


# ─── SAVE SESSION LOG ─────────────────────────────
@router.post("/session-log")
def save_session_log(
    data: SessionLogRequest,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):

    log = SessionLog(
        user_id=user.id,
        page=data.page,
        duration_seconds=data.duration_seconds,
    )
    db.add(log)
    db.commit()
    return {"message": "Session logged"}


# ─── GET ANALYTICS SUMMARY ────────────────────────
@router.get("/")
def get_analytics(user=Depends(get_current_user), db: Session = Depends(get_db)):

    # ── Quiz stats ──────────────────────────────
    quizzes = db.query(QuizResult).filter(QuizResult.user_id == user.id).all()
    total_quizzes = len(quizzes)
    avg_score = (
        round(sum(q.percentage for q in quizzes) / total_quizzes)
        if total_quizzes > 0
        else 0
    )

    # ── Recent quizzes (last 10) ─────────────────
    recent_quizzes = []
    for q in sorted(quizzes, key=lambda x: x.created_at, reverse=True)[:10]:
        recent_quizzes.append(
            {
                "subject": q.subject,
                "date": q.created_at.strftime("%Y-%m-%d"),
                "score": q.score,
                "total": q.total,
                "percentage": round(q.percentage),
            }
        )

    # ── Subject distribution ─────────────────────
    subject_counts = defaultdict(int)
    for q in quizzes:
        subject_counts[q.subject] += 1
    subject_data = [{"name": k, "value": v} for k, v in subject_counts.items()]

    # ── Session logs ─────────────────────────────
    logs = db.query(SessionLog).filter(SessionLog.user_id == user.id).all()

    # Page time in minutes (exclude non-feature pages)
    excluded_pages = {"Dashboard", "Analytics"}
    page_seconds = defaultdict(int)
    for log in logs:
        if log.page not in excluded_pages:
            page_seconds[log.page] += log.duration_seconds
    page_time = [
        {"page": page, "minutes": round(secs / 60, 1)}
        for page, secs in sorted(page_seconds.items(), key=lambda x: x[1], reverse=True)
    ]

    # ── Weekly study hours (last 7 days) ─────────
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    today = utc_now().date()
    weekly_map = defaultdict(float)

    for log in logs:
        log_date = log.created_at.date()
        diff = (today - log_date).days
        if 0 <= diff < 7:
            day_key = log.created_at.weekday()
            weekly_map[day_key] += log.duration_seconds / 3600

    weekly_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_idx = day.weekday()
        weekly_data.append(
            {
                "day": day_names[day_idx],
                "hours": round(weekly_map.get(day_idx, 0), 2),
            }
        )

    # ── Total study hours ────────────────────────
    total_seconds = sum(log.duration_seconds for log in logs)
    total_hours = round(total_seconds / 3600, 1)

    return {
        "total_hours": total_hours,
        "total_quizzes": total_quizzes,
        "avg_score": avg_score,
        "weekly_data": weekly_data,
        "subject_data": subject_data,
        "page_time": page_time,
        "recent_quizzes": recent_quizzes,
    }

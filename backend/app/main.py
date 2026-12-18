from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# ROUTERS
from app.api import (
    analytics,
    auth,
    flashcards,
    notes,
    quiz,
    rag_chat,
    timetable,
    upload,
)
from app.config import ORIGINS
from app.database import Base, engine
from app.limits import throttle


app = FastAPI(title="StudentGPT API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# CREATE ALL DATABASE TABLES
Base.metadata.create_all(bind=engine)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    error = exc.errors()[0]
    return JSONResponse(
        {
            "detail": f"{error['loc'][-1] if error['loc'] else 'request'}: {error['msg']}"
        },
        422,
    )


def ai_limit(user=Depends(auth.get_current_user)):
    throttle("generation", user.id, 15)


protected = [Depends(auth.get_current_user)]
app.include_router(auth.router, prefix="/api/auth")
app.include_router(notes.router, prefix="/api/notes", dependencies=[Depends(ai_limit)])
app.include_router(
    flashcards.router, prefix="/api/flashcards", dependencies=[Depends(ai_limit)]
)
app.include_router(quiz.router, prefix="/api/quiz", dependencies=[Depends(ai_limit)])
app.include_router(
    rag_chat.router, prefix="/api/chat", dependencies=[Depends(ai_limit)]
)
app.include_router(timetable.router, prefix="/api/timetable", dependencies=protected)
app.include_router(upload.router, prefix="/api/upload", dependencies=protected)
app.include_router(analytics.router, prefix="/api/analytics", dependencies=protected)


@app.get("/")
def home():
    return {"message": "StudentGPT Backend Running"}

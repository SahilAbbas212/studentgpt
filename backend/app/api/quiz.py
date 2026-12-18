import json
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.ai.groq_service import generate_notes

router = APIRouter()


class QuizRequest(BaseModel):
    text: str = Field(max_length=20000, pattern=r"\S")
    difficulty: Literal["easy", "medium", "hard"]
    count: int = Field(ge=1, le=50)


@router.post("/")
def generate_quiz(data: QuizRequest):

    # trim text to avoid token overflow
    text = data.text[:5000]

    prompt = f"""You are a quiz generator. Generate EXACTLY {data.count} MCQ questions from the text below.
Difficulty level: {data.difficulty}

STRICT RULES:
- Generate EXACTLY {data.count} questions.
- Each question must have exactly 4 short options (keep options under 60 characters each).
- Return ONLY a valid JSON array. No extra text, no markdown.
- Keep all text short to avoid hitting length limits.

JSON format:
[
  {{
    "question": "question text",
    "options": ["option1", "option2", "option3", "option4"],
    "answer": "correct option",
    "explanation": "short explanation"
  }}
]

TEXT:
{text}

Return EXACTLY {data.count} questions as a complete valid JSON array."""

    raw = generate_notes(prompt)
    try:
        quiz = json.loads(raw[raw.index("[") : raw.rindex("]") + 1])
        if len(quiz) != data.count:
            raise ValueError
        for item in quiz:
            options = item["options"]
            if (
                not isinstance(options, list)
                or len(options) != 4
                or len(set(options)) != 4
                or item["answer"] not in options
                or not all(
                    isinstance(v, str) and v.strip()
                    for v in [*options, item["question"], item["explanation"]]
                )
            ):
                raise ValueError
        return {"quiz": quiz}
    except (ValueError, KeyError, TypeError):
        raise HTTPException(502, "Invalid quiz. Try fewer questions.")

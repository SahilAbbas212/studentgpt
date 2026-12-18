import re

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.ai.groq_service import generate_notes

router = APIRouter()


class FlashcardRequest(BaseModel):
    text: str = Field(max_length=20000, pattern=r"\S")


@router.post("/")
def create_flashcards(data: FlashcardRequest):

    text = data.text[:5000]

    prompt = f"""
Generate ONLY 10 concise educational flashcards.

Rules:
- No markdown
- No headings
- One concept per card
- Keep answers short
- Maximum 2 lines per answer

Format:

Q: Question here
A: Answer here

Text:
{text}
"""

    flashcards = generate_notes(prompt)

    cards = re.findall(r"^Q:\s*(.+?)\s*^A:\s*(.+?)(?=^Q:|\Z)", flashcards, re.M | re.S)
    if len(cards) != 10 or any(not q.strip() or not a.strip() for q, a in cards):
        raise HTTPException(502, "Invalid flashcards. Please retry.")
    return {
        "cards": [{"question": q.strip(), "answer": a.strip()} for q, a in cards],
        "flashcards": flashcards,
    }

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ai.groq_service import generate_notes

router = APIRouter()


class ChatRequest(BaseModel):
    tone: str = Field(default="Academic", max_length=40)
    length: str = Field(default="Medium", max_length=30)
    language: str = Field(default="English", max_length=30)
    question: str = Field(max_length=10000, pattern=r"\S")


@router.post("/")
def chat(data: ChatRequest):

    question = data.question

    prompt = f"""
You are StudentGPT, an intelligent AI study assistant.

Answer educational questions clearly.

Rules:
- Use headings
- Use bullet points
- Use simple explanations
- Use markdown formatting
- Tone: {data.tone}. Length: {data.length}. Language: {data.language}.

Question:
{question}
"""

    answer = generate_notes(prompt)

    return {"answer": answer}

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ai.groq_service import generate_notes

router = APIRouter()


class NotesRequest(BaseModel):
    text: str = Field(max_length=20000, pattern=r"\S")


@router.post("/")
def create_notes(data: NotesRequest):

    # LIMIT INPUT FOR SPEED
    text = data.text[:5000]

    prompt = f"""
You are StudentGPT, an elite AI study assistant.

Create PREMIUM STUDY NOTES from the provided text.

RULES:
- Use BEAUTIFUL MARKDOWN formatting
- Use proper headings and subheadings
- Use bullet points
- Keep notes concise but detailed
- Highlight important concepts
- Add examples where useful
- Make content exam-friendly
- Keep response structured and clean

FORMAT STYLE:

# MAIN TOPIC

## Definition
> Important definition here

## Key Points
- Point 1
- Point 2

## Features
- Feature 1
- Feature 2

## Examples
- Example 1

## Summary
Short revision summary.

TEXT:
{text}
"""

    # GENERATE NOTES
    notes = generate_notes(prompt)

    return {"notes": notes}

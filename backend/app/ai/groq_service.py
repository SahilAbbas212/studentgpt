import os
from functools import lru_cache

from fastapi import HTTPException
from groq import APIError, APITimeoutError, Groq, RateLimitError


@lru_cache
def client():
    key = os.getenv("GROQ_API_KEY")
    if not key or not key.strip():
        raise HTTPException(
            503, "AI is not configured. Other study tools are available."
        )
    return Groq(api_key=key, timeout=45, max_retries=0)


def generate_notes(prompt):
    try:
        response = client().chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_completion_tokens=8192,
        )
    except RateLimitError:
        raise HTTPException(
            429, "AI usage limit reached. Please retry later."
        ) from None
    except APITimeoutError:
        raise HTTPException(504, "AI timed out. Try a shorter request.") from None
    except APIError:
        raise HTTPException(503, "AI unavailable. Please try again later.") from None
    if not response.choices or response.choices[0].finish_reason != "stop":
        raise HTTPException(502, "Incomplete AI response. Try a smaller request.")
    answer = response.choices[0].message.content
    if not answer or not answer.strip():
        raise HTTPException(502, "Empty AI response. Please retry.")
    return answer.strip()



import os
import json

import pytest
import httpx


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


@pytest.mark.asyncio
async def test_groq_writing_correction():

    if not GROQ_API_KEY:
        pytest.skip("GROQ_API_KEY is not configured")

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an English teacher. "
                    "Identify genuine grammar mistakes. "
                    "Return only valid JSON."
                )
            },
            {
                "role": "user",
                "content": """
                Correct this B2 English writing:

                I have went to London last weekend.
                She don't like studying English.
                I am agree with your opinion.

                Return this JSON structure:
                {
                    "errors": [
                        {
                            "original_text": "...",
                            "corrected_text": "...",
                            "category": "grammar",
                            "explanation": "..."
                        }
                    ]
                }
                """
            }
        ],
        "temperature": 0,
        "max_completion_tokens": 1500,
        "response_format": {
            "type": "json_object"
        }
    }

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=60) as client:

        response = await client.post(
            GROQ_URL,
            headers=headers,
            json=payload
        )

    assert response.status_code == 200, (
        f"Groq API error: {response.status_code} "
        f"{response.text}"
    )

    result = response.json()

    assert "choices" in result
    assert len(result["choices"]) > 0

    content = result["choices"][0]["message"]["content"]

    correction = json.loads(content)

    assert "errors" in correction
    assert isinstance(correction["errors"], list)

    print("\nMODEL:", GROQ_MODEL)
    print("\nDETECTED ERRORS:")
    print(json.dumps(
        correction,
        indent=4,
        ensure_ascii=False
    ))

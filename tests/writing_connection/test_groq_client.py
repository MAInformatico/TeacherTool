
import json
import httpx
import pytest

from WritingCorrection.infrastructure.groq_client import (
    GroqClient,
    GroqRateLimitError,
    GroqResponseError
)
from helpers import create_page

from WritingCorrection.domain.schemas import (
    OCRPage,
    OCRWord,
    BoundingBox
)


def create_page():

    words = [
        OCRWord(
            id="p1_w1",
            text="I",
            box=BoundingBox(
                x=0.1, y=0.2, width=0.02, height=0.02
            ),
            confidence=0.99
        ),
        OCRWord(
            id="p1_w2",
            text="have",
            box=BoundingBox(
                x=0.13, y=0.2, width=0.04, height=0.02
            ),
            confidence=0.99
        ),
        OCRWord(
            id="p1_w3",
            text="went",
            box=BoundingBox(
                x=0.18, y=0.2, width=0.04, height=0.02
            ),
            confidence=0.99
        )
    ]

    return [
        OCRPage(
            page=1,
            width=1000,
            height=1400,
            text="I have went",
            words=words
        )
    ]


def fake_handler(request):

    return httpx.Response(
        200,
        json={
            "choices": [
                {
                    "message": {
                        "content": json.dumps({
                            "errors": [
                                {
                                    "original_text": "I have went",
                                    "corrected_text": "I have gone",
                                    "category": "grammar",
                                    "explanation": "Incorrect participle.",
                                    "page": 1,
                                    "word_ids": [
                                        "p1_w1",
                                        "p1_w2",
                                        "p1_w3"
                                    ],
                                    "confidence": 0.98
                                }
                            ]
                        })
                    }
                }
            ]
        }
    )


@pytest.mark.asyncio
async def test_groq_client_success():

    transport = httpx.MockTransport(fake_handler)

    async with httpx.AsyncClient(
        transport=transport
    ) as client:

        groq = GroqClient(http_client=client)

        result = await groq.detect_errors(
            "B2",
            create_page()
        )

    assert len(result) == 1
    assert result[0]["original_text"] == "I have went"


@pytest.mark.asyncio
async def test_groq_rate_limit():

    def handler(request):
        return httpx.Response(429)

    transport = httpx.MockTransport(handler)

    async with httpx.AsyncClient(
        transport=transport
    ) as client:

        groq = GroqClient(http_client=client)

        with pytest.raises(GroqRateLimitError):
            await groq.detect_errors(
                "B2",
                create_page()
            )


@pytest.mark.asyncio
async def test_groq_invalid_json():

    def handler(request):
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": "not valid json"
                        }
                    }
                ]
            }
        )

    transport = httpx.MockTransport(handler)

    async with httpx.AsyncClient(
        transport=transport
    ) as client:

        groq = GroqClient(http_client=client)

        with pytest.raises(GroqResponseError):
            await groq.detect_errors(
                "B2",
                create_page()
            )


import json
import httpx

from WritingCorrection.config import settings
from WritingCorrection.prompts.writing_correction import (
    build_correction_prompt
)


class GroqError(Exception):
    pass


class GroqRateLimitError(GroqError):
    pass


class GroqResponseError(GroqError):
    pass


class GroqClient:

    def __init__(self, http_client=None):
        self.http_client = http_client

    async def detect_errors(self, level: str, pages: list) -> list:

        if not settings.GROQ_API_KEY:
            raise GroqError("GROQ_API_KEY is not configured")

        prompt = build_correction_prompt(level, pages)

        payload = {
            "model": settings.GROQ_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a precise English writing "
                        "error detection assistant. "
                        "Return only valid JSON."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0,
            "max_completion_tokens": 4000,
            "response_format": {
                "type": "json_object"
            }
        }

        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        url = (
            settings.GROQ_BASE_URL.rstrip("/")
            + "/chat/completions"
        )

        try:
            if self.http_client is not None:
                response = await self.http_client.post(
                    url,
                    headers=headers,
                    json=payload
                )
            else:
                async with httpx.AsyncClient(
                    timeout=settings.REQUEST_TIMEOUT
                ) as client:
                    response = await client.post(
                        url,
                        headers=headers,
                        json=payload
                    )

            if response.status_code == 429:
                raise GroqRateLimitError(
                    "Groq rate limit reached. Try again later."
                )

            if response.status_code in (401, 403):
                raise GroqError(
                    "Groq authentication failed."
                )

            response.raise_for_status()

        except GroqError:
            raise

        except httpx.TimeoutException as exc:
            raise GroqError(
                "Groq request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise GroqError(
                f"Groq HTTP error: {exc.response.status_code}"
            ) from exc

        except httpx.HTTPError as exc:
            raise GroqError(
                "Could not connect to Groq."
            ) from exc

        try:
            result = response.json()

            content = (
                result["choices"][0]["message"]["content"]
            )

            data = json.loads(content)

            errors = data["errors"]

            if not isinstance(errors, list):
                raise ValueError("Errors must be a list")

            return errors

        except (
            KeyError,
            IndexError,
            TypeError,
            ValueError
        ) as exc:

            raise GroqResponseError(
                "Groq returned an invalid response."
            ) from exc

    async def aclose(self):
        if self.http_client is not None:
            await self.http_client.aclose()

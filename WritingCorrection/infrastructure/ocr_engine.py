
import httpx

from WritingCorrection.config import settings
from WritingCorrection.domain.schemas import (
    OCRPage,
    OCRWord,
    BoundingBox
)


class OCRError(Exception):
    pass


class OCREngine:

    async def recognize(self, image: bytes) -> list[OCRPage]:
        raise NotImplementedError


class HTTPManagedOCREngine(OCREngine):

    async def recognize(self, image: bytes) -> list[OCRPage]:

        if not settings.OCR_API_URL:
            raise OCRError("OCR_API_URL is not configured")

        headers = {}

        if settings.OCR_API_KEY:
            headers["Authorization"] = (
                f"Bearer {settings.OCR_API_KEY}"
            )

        try:
            async with httpx.AsyncClient(
                timeout=settings.REQUEST_TIMEOUT
            ) as client:

                response = await client.post(
                    settings.OCR_API_URL,
                    headers=headers,
                    files={
                        "file": (
                            "writing.jpg",
                            image,
                            "application/octet-stream"
                        )
                    }
                )

                response.raise_for_status()
                payload = response.json()

        except (httpx.HTTPError, ValueError) as exc:
            raise OCRError(
                f"OCR provider error: {exc}"
            ) from exc

        try:
            pages = []

            for page_data in payload["pages"]:

                words = [
                    OCRWord(
                        id=word["id"],
                        text=word["text"],
                        box=BoundingBox(**word["box"]),
                        confidence=word["confidence"]
                    )
                    for word in page_data["words"]
                ]

                pages.append(
                    OCRPage(
                        page=page_data["page"],
                        width=page_data["width"],
                        height=page_data["height"],
                        text=page_data["text"],
                        words=words
                    )
                )

            return pages

        except (KeyError, TypeError, ValueError) as exc:
            raise OCRError(
                "Invalid OCR response format"
            ) from exc

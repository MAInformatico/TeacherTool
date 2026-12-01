
import pytest

from WritingCorrection.application.correction_service import (
    WritingCorrectionService
)

from WritingCorrection.domain.schemas import (
    OCRPage,
    OCRWord,
    BoundingBox,
    WritingLevel
)


class MockOCR:

    async def recognize(self, image):

        return [
            OCRPage(
                page=1,
                width=1000,
                height=1400,
                text="I have went to London",
                words=[
                    OCRWord(
                        id="temp1",
                        text="I",
                        box=BoundingBox(
                            x=0.1, y=0.2,
                            width=0.02, height=0.02
                        ),
                        confidence=0.99
                    ),
                    OCRWord(
                        id="temp2",
                        text="have",
                        box=BoundingBox(
                            x=0.13, y=0.2,
                            width=0.04, height=0.02
                        ),
                        confidence=0.99
                    ),
                    OCRWord(
                        id="temp3",
                        text="went",
                        box=BoundingBox(
                            x=0.18, y=0.2,
                            width=0.04, height=0.02
                        ),
                        confidence=0.99
                    )
                ]
            )
        ]


class MockGrok:

    async def detect_errors(self, level, pages):

        assert level == "B2"

        return [
            {
                "original_text": "have went",
                "corrected_text": "have gone",
                "category": "grammar",
                "explanation": "Incorrect past participle.",
                "page": 1,
                "word_ids": ["p1_w2", "p1_w3"],
                "confidence": 0.98
            }
        ]


@pytest.mark.asyncio
async def test_correction_pipeline():

    service = WritingCorrectionService(
        ocr_engine=MockOCR(),
        groq_client=MockGrok()
    )

    result = await service.correct(
        images=[b"fake-image"],
        level=WritingLevel.B2
    )

    assert result.pages == 1
    assert len(result.errors) == 1

    error = result.errors[0]

    assert error.original_text == "have went"
    assert error.corrected_text == "have gone"
    assert error.category == "grammar"

    assert error.location.x == 0.13
    assert error.location.width == pytest.approx(0.09)

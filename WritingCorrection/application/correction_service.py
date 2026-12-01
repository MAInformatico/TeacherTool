from WritingCorrection.infrastructure.ocr_engine import OCREngine
from WritingCorrection.infrastructure.groq_client import GroqClient
from WritingCorrection.application.error_validator import ErrorValidator
from WritingCorrection.infrastructure.annotation_engine import (
    build_error_annotations
)

from WritingCorrection.domain.schemas import (
    WritingCorrectionResponse,
    WritingLevel
)


class WritingCorrectionService:

    def __init__(
        self,
        ocr_engine: OCREngine,
        groq_client: GroqClient
    ):
        self.ocr_engine = ocr_engine
        self.groq_client = groq_client

    async def correct(
        self,
        images: list[bytes],
        level: WritingLevel
    ) -> WritingCorrectionResponse:

        pages = []

        for index, image in enumerate(images):

            recognized = await self.ocr_engine.recognize(image)

            if len(recognized) != 1:
                raise ValueError(
                    "Each uploaded image must produce exactly one page"
                )

            page = recognized[0]
            page.page = index + 1

            for word_index, word in enumerate(page.words):
                word.id = f"p{page.page}_w{word_index + 1}"

            pages.append(page)

        detected_errors = await self.groq_client.detect_errors(
            level=level.value,
            pages=pages
        )

        valid_errors = ErrorValidator.validate(
            detected_errors=detected_errors,
            pages=pages
        )

        errors = build_error_annotations(
            detected_errors=valid_errors,
            pages=pages
        )

        return WritingCorrectionResponse(
            level=level,
            pages=len(pages),
            transcription=pages,
            errors=errors
        )

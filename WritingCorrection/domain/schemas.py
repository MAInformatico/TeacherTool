
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, model_validator


class WritingLevel(str, Enum):
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"


class ErrorCategory(str, Enum):
    GRAMMAR = "grammar"
    VOCABULARY = "vocabulary"
    SPELLING = "spelling"
    PUNCTUATION = "punctuation"
    WORD_ORDER = "word_order"
    SENTENCE_STRUCTURE = "sentence_structure"
    COLLOCATION = "collocation"
    OTHER = "other"


class BoundingBox(BaseModel):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    width: float = Field(gt=0, le=1)
    height: float = Field(gt=0, le=1)

    @model_validator(mode="after")
    def validate_bounds(self):
        if self.x + self.width > 1.001:
            raise ValueError("Bounding box exceeds image width")

        if self.y + self.height > 1.001:
            raise ValueError("Bounding box exceeds image height")

        return self


class OCRWord(BaseModel):
    id: str
    text: str
    box: BoundingBox
    confidence: float = Field(ge=0, le=1)


class OCRPage(BaseModel):
    page: int
    width: int
    height: int
    text: str
    words: list[OCRWord]


class WritingError(BaseModel):
    id: str
    page: int
    original_text: str
    corrected_text: str
    category: ErrorCategory
    explanation: str
    location: BoundingBox
    confidence: float = Field(ge=0, le=1)


class WritingCorrectionResponse(BaseModel):
    level: WritingLevel
    pages: int
    transcription: list[OCRPage]
    errors: list[WritingError]

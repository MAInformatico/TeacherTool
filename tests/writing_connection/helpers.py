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
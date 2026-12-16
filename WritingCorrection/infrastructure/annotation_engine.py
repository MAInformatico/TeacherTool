
from WritingCorrection.domain.schemas import (
    BoundingBox,
    WritingError,
    ErrorCategory
)


class AnnotationError(Exception):
    pass


def build_error_annotations(
    detected_errors: list,
    pages: list
) -> list:

    page_map = {
        page.page: page
        for page in pages
    }

    annotations = []

    for index, error in enumerate(detected_errors):

        try:
            page_number = int(error["page"])
            word_ids = error["word_ids"]

            if not isinstance(word_ids, list) or not word_ids:
                continue

            page = page_map.get(page_number)

            if page is None:
                continue

            words = {
                word.id: word
                for word in page.words
            }

            selected = [
                words[word_id]
                for word_id in word_ids
                if word_id in words
            ]

            # No accept partial locations.
            if len(selected) != len(word_ids):
                continue

            x1 = min(w.box.x for w in selected)
            y1 = min(w.box.y for w in selected)

            x2 = max(
                w.box.x + w.box.width
                for w in selected
            )

            y2 = max(
                w.box.y + w.box.height
                for w in selected
            )

            box = BoundingBox(
                x=x1,
                y=y1,
                width=x2 - x1,
                height=y2 - y1
            )

            annotations.append(
                WritingError(
                    id=f"error_{index + 1:03d}",
                    page=page_number,
                    original_text=error["original_text"],
                    corrected_text=error["corrected_text"],
                    category=ErrorCategory(error["category"]),
                    explanation=error["explanation"],
                    location=box,
                    confidence=error["confidence"]
                )
            )

        except (
            KeyError,
            ValueError,
            TypeError
        ):
            # A invalid error was returned by the Grok API, or the error is in a
            # wrong zone in the document.
            continue

    return annotations


from WritingCorrection.domain.schemas import ErrorCategory


class ErrorValidator:

    MAX_ERRORS = 100
    MIN_OCR_CONFIDENCE = 0.50

    @classmethod
    def validate(cls, detected_errors: list, pages: list) -> list:

        if len(detected_errors) > cls.MAX_ERRORS:
            raise ValueError("Too many errors returned by Groq")

        page_map = {
            page.page: page
            for page in pages
        }

        valid_errors = []

        for error in detected_errors:

            try:
                page_number = int(error["page"])
                word_ids = error["word_ids"]

                if page_number not in page_map:
                    continue

                if not isinstance(word_ids, list) or not word_ids:
                    continue

                if len(word_ids) > 30:
                    continue

                if not all(isinstance(item, str) for item in word_ids):
                    continue

                if len(set(word_ids)) != len(word_ids):
                    continue

                page = page_map[page_number]

                words = {
                    word.id: word
                    for word in page.words
                }

                selected_words = []

                for word_id in word_ids:

                    word = words.get(word_id)

                    if word is None:
                        raise ValueError("Unknown word identifier")

                    if word.confidence < cls.MIN_OCR_CONFIDENCE:
                        raise ValueError("Unreliable OCR fragment")

                    selected_words.append(word)

                category = ErrorCategory(error["category"])

                original = error["original_text"]
                corrected = error["corrected_text"]
                explanation = error["explanation"]
                confidence = float(error["confidence"])

                if not all(
                    isinstance(value, str) and value.strip()
                    for value in (original, corrected, explanation)
                ):
                    continue

                if len(original) > 1000 or len(corrected) > 1000:
                    continue

                if len(explanation) > 2000:
                    continue

                if not 0 <= confidence <= 1:
                    continue

                recognized_text = " ".join(
                    word.text for word in selected_words
                )

                if original.strip().casefold() != recognized_text.strip().casefold():
                    continue

                valid_errors.append({
                    **error,
                    "category": category.value
                })

            except (
                KeyError,
                TypeError,
                ValueError,
                OverflowError
            ):
                continue

        return valid_errors

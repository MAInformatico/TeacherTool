
from WritingCorrection.application.error_validator import ErrorValidator
from helpers import create_page


def test_valid_error_is_accepted():

    errors = [{
        "original_text": "I have went",
        "corrected_text": "I have gone",
        "category": "grammar",
        "explanation": "Incorrect participle.",
        "page": 1,
        "word_ids": ["p1_w1", "p1_w2", "p1_w3"],
        "confidence": 0.98
    }]

    result = ErrorValidator.validate(
        errors,
        create_page()
    )

    assert len(result) == 1


def test_unknown_word_is_rejected():

    errors = [{
        "original_text": "I have went",
        "corrected_text": "I have gone",
        "category": "grammar",
        "explanation": "Incorrect participle.",
        "page": 1,
        "word_ids": ["p1_w1", "p1_w2", "p1_w999"],
        "confidence": 0.98
    }]

    result = ErrorValidator.validate(
        errors,
        create_page()
    )

    assert result == []


def test_wrong_original_text_is_rejected():

    errors = [{
        "original_text": "She is happy",
        "corrected_text": "She was happy",
        "category": "grammar",
        "explanation": "Incorrect tense.",
        "page": 1,
        "word_ids": ["p1_w1", "p1_w2", "p1_w3"],
        "confidence": 0.98
    }]

    result = ErrorValidator.validate(
        errors,
        create_page()
    )

    assert result == []

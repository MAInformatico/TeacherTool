import pytest

from WritingCorrection.config import settings


@pytest.fixture(autouse=True)
def mock_groq_api_key(monkeypatch):
    monkeypatch.setattr(
        settings,
        "GROQ_API_KEY",
        "test-api-key"
    )
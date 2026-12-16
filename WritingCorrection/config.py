
import os


class Settings:

    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

    GROQ_MODEL = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    GROQ_BASE_URL = (
        "https://api.groq.com/openai/v1"
    )

    OCR_API_URL = os.getenv("OCR_API_URL", "")
    OCR_API_KEY = os.getenv("OCR_API_KEY", "")

    MAX_IMAGE_SIZE = 10 * 1024 * 1024
    MAX_IMAGE_PIXELS = 20_000_000
    MAX_IMAGES = 2

    ALLOWED_FORMATS = {
        "JPEG",
        "PNG",
        "WEBP"
    }

    REQUEST_TIMEOUT = 60
    MAX_CONCURRENT_CORRECTIONS = 1


settings = Settings()

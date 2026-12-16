
import asyncio
import io

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException
)

from PIL import Image, UnidentifiedImageError

from WritingCorrection.config import settings
from WritingCorrection.domain.schemas import (
    WritingLevel
)
from WritingCorrection.application.correction_service import (
    WritingCorrectionService
)
from WritingCorrection.infrastructure.ocr_engine import (
    HTTPManagedOCREngine,
    OCRError
)
from WritingCorrection.infrastructure.groq_client import (
    GroqClient,
    GroqError,
    GroqRateLimitError,
    GroqResponseError
)


router = APIRouter(
    prefix="/writing",
    tags=["Writing Correction"]
)

semaphore = asyncio.Semaphore(
    settings.MAX_CONCURRENT_CORRECTIONS
)

service = WritingCorrectionService(
    ocr_engine=HTTPManagedOCREngine(),
    groq_client=GroqClient()
)


def validate_image(data: bytes):

    if len(data) > settings.MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds maximum allowed size"
        )

    try:
        with Image.open(io.BytesIO(data)) as image:

            if image.format not in settings.ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=415,
                    detail="Unsupported image format"
                )

            if image.width * image.height > settings.MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=413,
                    detail="Image resolution is too large"
                )

            if image.width < 300 or image.height < 300:
                raise HTTPException(
                    status_code=422,
                    detail="Image resolution is insufficient"
                )

            if image.getexif():
                raise HTTPException(
                    status_code=422,
                    detail="Image must have EXIF metadata removed"
                )

            image.verify()

    except HTTPException:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError
    ) as exc:

        raise HTTPException(
            status_code=422,
            detail="Invalid image"
        ) from exc


@router.get("/health")
async def writing_health():

    return {
        "status": "available",
        "module": "writing_correction"
    }


@router.post("/correct")
async def correct_writing(
    images: list[UploadFile] = File(...),
    level: WritingLevel = Form(...),
    anonymized: bool = Form(...)
):

    if anonymized is not True:
        raise HTTPException(
            status_code=400,
            detail="Images must be anonymized on the client"
        )

    if not 1 <= len(images) <= settings.MAX_IMAGES:
        raise HTTPException(
            status_code=400,
            detail="Upload between 1 and 2 images"
        )

    image_data = []

    for upload in images:

        data = await upload.read(
            settings.MAX_IMAGE_SIZE + 1
        )

        validate_image(data)

        image_data.append(data)

    try:
        async with semaphore:

            result = await service.correct(
                images=image_data,
                level=level
            )

            return result

    except OCRError as exc:
        raise HTTPException(
            status_code=502,
            detail="OCR provider unavailable"
        ) from exc

    except GroqRateLimitError as exc:
        raise HTTPException(
            status_code=429,
            detail="Groq usage limit reached. Try again later."
        ) from exc

    except GroqResponseError as exc:
        raise HTTPException(
            status_code=502,
            detail="Invalid response from Groq."
        ) from exc

    except GroqError as exc:
        raise HTTPException(
            status_code=502,
            detail="Groq service unavailable."
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    finally:
        image_data.clear()

        for upload in images:
            await upload.close()


import pytest

from pydantic import ValidationError

from WritingCorrection.domain.schemas import (
    BoundingBox,
    WritingLevel,
    WritingCorrectionResponse
)


def test_valid_bounding_box():

    box = BoundingBox(
        x=0.2,
        y=0.3,
        width=0.2,
        height=0.1
    )

    assert box.x == 0.2


def test_invalid_bounding_box():

    with pytest.raises(ValidationError):

        BoundingBox(
            x=0.9,
            y=0.3,
            width=0.2,
            height=0.1
        )


def test_valid_levels():

    assert WritingLevel.B1 == "B1"
    assert WritingLevel.B2 == "B2"
    assert WritingLevel.C1 == "C1"

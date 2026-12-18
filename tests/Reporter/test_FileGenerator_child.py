from pathlib import Path

from docx import Document

from Reporter.FileGenerator_child import filegenerator_child


def test_use_english_score_uses_its_own_points():
    values = {
        "Name": ["Antonio"],
        "Reading": ["1/2"],
        "Use_English": ["2/3"],
        "Writing": ["3/4"],
        "Listening": ["4/5"],
        "Speaking": ["5/6"],
    }
    generator = filegenerator_child("B2", 1, 1, values)

    _, results, _, _ = generator.get_info([], [], [], [], [], [])

    assert results["Use_English"] == [66.67]
    assert results["Overall"] == [71.0]


def test_b1_does_not_require_or_average_use_english():
    values = {
        "Name": ["Antonio"],
        "Reading": ["1/2"],
        "Writing": ["3/4"],
        "Listening": ["4/5"],
        "Speaking": ["5/6"],
    }
    generator = filegenerator_child("B1", 1, 1, values)

    _, results, _, _ = generator.get_info([], [], [], [], [], [])

    assert results["Use_English"] == ["X"]
    assert results["Overall"] == [72.0]


def test_generated_report_preserves_template():
    values = {
        "Name": ["Antonio"],
        "Reading": ["1/2"],
        "Use_English": ["2/3"],
        "Writing": ["3/4"],
        "Listening": ["4/5"],
        "Speaking": ["5/6"],
    }
    generator = filegenerator_child("B2", 1, 1, values)
    _, results, _, _ = generator.get_info([], [], [], [], [], [])
    template_path = Path(__file__).parents[2] / "test.docx"
    original_template = template_path.read_bytes()

    report_path = Path(generator.generate_files(results, 1))
    try:
        report = Document(report_path)
        assert report.tables[0].rows[1].cells[0].text == "Antonio"
        assert template_path.read_bytes() == original_template
    finally:
        report_path.unlink(missing_ok=True)


def test_missing_writing_is_excluded_from_overall():
    values = {
        "Name": ["Antonio"],
        "Reading": ["1/2"],
        "Listening": ["4/5"],
        "Writing": [""],
        "Speaking": ["5/6"],
        "Use_English": ["2/3"],
    }
    generator = filegenerator_child("B2", 1, 1, values)

    _, results, _, _ = generator.get_info([], [], [], [], [], [])

    assert results["Writing"] == ["X"]
    assert results["Overall"] == [70.0]


def test_missing_category_key_does_not_raise():
    values = {
        "Name": ["Antonio"],
        "Reading": ["1/2"],
    }
    generator = filegenerator_child("B2", 1, 1, values)

    _, results, _, _ = generator.get_info([], [], [], [], [], [])

    assert results["Listening"] == ["X"]
    assert results["Writing"] == ["X"]
    assert results["Speaking"] == ["X"]
    assert results["Use_English"] == ["X"]
    assert results["Overall"] == [50.0]


def test_docx_fraction_helper_preserves_input_and_marks_missing():
    values = {
        "Reading": ["40/50"],
        "Listening": [""],
    }

    assert filegenerator_child._fraction(values, "Reading", 0) == "40/50"
    assert filegenerator_child._fraction(values, "Listening", 0) == "X"
    assert filegenerator_child._fraction(values, "Speaking", 0) == "X"


def test_overall_is_calculated_from_exact_percentages():
    values = {
        "Reading": ["8/42"],
        "Listening": ["13/28"],
        "Writing": ["20/40"],
        "Speaking": ["22/30"],
        "Use_English": [""],
    }

    assert filegenerator_child._overall(values, 0, "B1") == 47

    values["Use_English"] = [""]
    assert filegenerator_child._overall(values, 0, "B2") == 47

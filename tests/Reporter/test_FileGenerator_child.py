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
    assert results["Overall"] == [73.0]

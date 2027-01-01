import pytest

from evaluation.benchmark import (
    values_match,
    percentage,
    evaluate_dataset
)


def test_matching_values():
    assert values_match("Delhi", "Delhi")


def test_different_values():
    assert not values_match("Delhi", "Mumbai")


def test_list_order():
    assert values_match(
        ["car", "truck"],
        ["truck", "car"]
    )


def test_unknown_values():
    assert values_match(None, None)


def test_boolean_not_integer():
    assert not values_match(1, True)


def test_percentage():
    assert percentage(8, 10) == 80.0


def test_empty_percentage():
    assert percentage(0, 0) is None


def test_evaluation():

    dataset = [{
        "id": "TEST-001",
        "synthetic": True,
        "text": (
            "Road accident reported.\n"
            "FIR Number: 123/2026"
        ),
        "expected_category": "road_accident",
        "expected": {
            "fir_number": "123/2026",
            "accident_location": None
        }
    }]

    result = evaluate_dataset(dataset)

    assert result["classification_accuracy"] == 100
    assert result["field_accuracy"] == 100
    assert result["failures"] == []


def test_reject_non_synthetic():

    with pytest.raises(ValueError):

        evaluate_dataset([{
            "synthetic": False
        }])
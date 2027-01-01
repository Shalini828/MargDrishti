import json
from pathlib import Path

from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.classifier import classify_fir
from fir_intelligence.hybrid_extractor import hybrid_extract


def values_match(expected, actual):

    if isinstance(expected, list):
        return (
            isinstance(actual, list)
            and sorted(expected) == sorted(actual)
        )

    return type(expected) is type(actual) and expected == actual


def percentage(correct, total):

    if total == 0:
        return None

    return round(correct / total * 100, 2)


def evaluate_dataset(dataset, client=None):

    classification_correct = 0
    fields_correct = 0
    fields_total = 0

    known_correct = 0
    known_total = 0

    unknown_correct = 0
    unknown_total = 0

    failures = []

    for sample in dataset:

        if sample.get("synthetic") is not True:
            raise ValueError(
                "Only synthetic samples are permitted."
            )

        document = ExtractedDocument(
            filename=f"{sample['id']}.pdf",
            total_pages=1,
            pages=[
                ExtractedPage(
                    page_number=1,
                    text=sample["text"]
                )
            ]
        )

        classification = classify_fir(
            document.full_text
        )

        if classification.category == sample["expected_category"]:
            classification_correct += 1
        else:
            failures.append({
                "sample": sample["id"],
                "field": "classification",
                "expected": sample["expected_category"],
                "actual": classification.category
            })

        record = hybrid_extract(document, client)

        for field_name, expected in sample["expected"].items():

            actual = getattr(record, field_name).value

            fields_total += 1

            correct = values_match(expected, actual)

            if correct:
                fields_correct += 1

            if expected is None:
                unknown_total += 1

                if correct:
                    unknown_correct += 1

            else:
                known_total += 1

                if correct:
                    known_correct += 1

            if not correct:

                failures.append({
                    "sample": sample["id"],
                    "field": field_name,
                    "expected": expected,
                    "actual": actual
                })

    return {
        "total_documents": len(dataset),
        "classification_accuracy": percentage(
            classification_correct, len(dataset)
        ),
        "field_accuracy": percentage(
            fields_correct, fields_total
        ),
        "known_field_accuracy": percentage(
            known_correct, known_total
        ),
        "unknown_field_accuracy": percentage(
            unknown_correct, unknown_total
        ),
        "correct_fields": fields_correct,
        "total_fields": fields_total,
        "failures": failures
    }


def main():

    dataset_path = (
        Path(__file__).resolve().parents[1]
        / "samples"
        / "synthetic"
        / "dataset.json"
    )

    with dataset_path.open(
        encoding="utf-8"
    ) as file:

        dataset = json.load(file)

    results = evaluate_dataset(dataset)

    print(json.dumps(
        results,
        ensure_ascii=False,
        indent=2
    ))


if __name__ == "__main__":
    main()
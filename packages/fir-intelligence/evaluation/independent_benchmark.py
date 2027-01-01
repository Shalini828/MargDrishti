import json
from pathlib import Path

from evaluation.benchmark import evaluate_dataset


def main():

    dataset_path = (
        Path(__file__).resolve().parents[1]
        / "samples"
        / "synthetic"
        / "independent_dataset.json"
    )

    with dataset_path.open(
        encoding="utf-8"
    ) as file:

        dataset = json.load(file)

    results = evaluate_dataset(dataset)

    results["dataset_type"] = (
        "Independent synthetic evaluation"
    )

    results["extraction_mode"] = (
        "Offline rule-based and narrative extraction"
    )

    print(json.dumps(
        results,
        ensure_ascii=False,
        indent=2
    ))


if __name__ == "__main__":
    main()
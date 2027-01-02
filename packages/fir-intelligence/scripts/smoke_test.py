import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

from fir_intelligence import analyze_fir


def main():
    with TemporaryDirectory() as temp_dir:

        pdf_path = Path(temp_dir) / "synthetic_fir.pdf"

        text = (
            "Synthetic Road Accident Report\n"
            "FIR Number: 301/2026\n"
            "Accident Date: 15/12/2026\n"
            "Accident Location: Example Road\n"
            "Vehicles Involved: Car and Bus\n"
            "Injuries: 1"
        )

        with pymupdf.open() as document:
            page = document.new_page()
            page.insert_text((50, 50), text, fontsize=12)
            document.save(str(pdf_path))

        result = analyze_fir(
            file_path=pdf_path,
            language="eng+hin"
        )

        response = result.model_dump(mode="json")

        assert result.classification.category == "road_accident"
        assert result.accident_record.fir_number.value == "301/2026"
        assert result.accident_record.accident_location.value == "Example Road"
        assert result.requires_human_review is True
        assert result.status == "review_required"

        assert result.accident_record.fir_number.evidence
        assert result.metadata.total_pages == 1

        print("\n=== FIR PROCESSING RESPONSE ===\n")

        print(json.dumps(
            response,
            indent=2,
            ensure_ascii=False
        ))

        print("\n=== INTEGRATION SMOKE TEST ===")
        print("PDF processing: PASS")
        print("Accident classification: PASS")
        print("Structured extraction: PASS")
        print("Source evidence: PASS")
        print("Human review requirement: PASS")
        print("JSON serialization: PASS")
        print("\nALL SMOKE TEST CHECKS PASSED")


if __name__ == "__main__":
    main()
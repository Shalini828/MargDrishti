from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.hybrid_extractor import (
    hybrid_extract
)


class MockClient:

    def generate(self, prompt):

        return {
            "accident_location": {
                "value": "Example Road",
                "page_number": 1,
                "source_text": (
                    "A road accident occurred "
                    "on Example Road."
                )
            }
        }


def make_document(text):

    return ExtractedDocument(
        filename="synthetic.pdf",
        total_pages=1,
        pages=[
            ExtractedPage(
                page_number=1,
                text=text
            )
        ]
    )


def test_rule_only_extraction():

    document = make_document(
        "Road accident reported.\n"
        "FIR Number: 123/2026"
    )

    result = hybrid_extract(document)

    assert result.fir_number.value == "123/2026"


def test_hybrid_extraction():

    document = make_document(
        "FIR Number: 123/2026\n"
        "A road accident occurred on Example Road."
    )

    result = hybrid_extract(
        document,
        MockClient()
    )

    assert result.fir_number.value == "123/2026"

    assert result.accident_location.value == (
        "Example Road"
    )


def test_non_accident_filter():

    document = make_document(
        "A mobile phone theft was reported."
    )

    result = hybrid_extract(
        document,
        MockClient()
    )

    assert result.accident_location.value is None


def test_conflicting_values():

    document = make_document(
        "Accident Location: Sample Street\n"
        "A road accident occurred on Example Road."
    )

    result = hybrid_extract(
        document,
        MockClient()
    )

    assert result.accident_location.value == (
        "Sample Street"
    )

    assert result.accident_location.confidence == "low"

    assert any(
        "Conflicting extraction" in warning
        for warning in result.warnings
    )
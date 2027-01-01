from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.llm_extractor import (
    extract_with_llm
)


class MockClient:

    def __init__(self, response):
        self.response = response

    def generate(self, prompt):
        return self.response


class FailedClient:

    def generate(self, prompt):
        raise RuntimeError("API unavailable")


def make_document():

    return ExtractedDocument(
        filename="synthetic.pdf",
        total_pages=1,
        pages=[
            ExtractedPage(
                page_number=1,
                text=(
                    "A road accident occurred "
                    "on Example Road."
                )
            )
        ]
    )


def test_contextual_extraction():

    client = MockClient({
        "accident_location": {
            "value": "Example Road",
            "page_number": 1,
            "source_text": (
                "A road accident occurred "
                "on Example Road."
            )
        }
    })

    result = extract_with_llm(
        make_document(),
        client
    )

    assert result.accident_location.value == (
        "Example Road"
    )

    assert result.accident_location.verified is False


def test_hallucinated_evidence():

    client = MockClient({
        "accident_location": {
            "value": "Mumbai",
            "page_number": 1,
            "source_text": "Accident occurred in Mumbai."
        }
    })

    result = extract_with_llm(
        make_document(),
        client
    )

    assert result.accident_location.value is None
    assert result.warnings


def test_missing_fields():

    result = extract_with_llm(
        make_document(),
        MockClient({})
    )

    assert result.fir_number.value is None


def test_failed_api():

    result = extract_with_llm(
        make_document(),
        FailedClient()
    )

    assert result.warnings
    assert result.accident_location.value is None


def test_unsupported_value():

    client = MockClient({
        "accident_location": {
            "value": "Mumbai",
            "page_number": 1,
            "source_text": (
                "A road accident occurred "
                "on Example Road."
            )
        }
    })

    result = extract_with_llm(
        make_document(),
        client
    )

    assert result.accident_location.value is None
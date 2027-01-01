from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.casualty_extractor import (
    extract_casualty_fields
)

from fir_intelligence.extractor import (
    extract_accident_record
)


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


def test_extract_age():

    result = extract_casualty_fields(
        make_document("Victim Age: 32")
    )

    assert result["victim_age"].value == 32


def test_extract_gender():

    result = extract_casualty_fields(
        make_document("Victim Gender: Female")
    )

    assert result["victim_gender"].value == "female"


def test_extract_severity():

    result = extract_casualty_fields(
        make_document("Accident Severity: Serious")
    )

    assert result["severity"].value == "serious"


def test_extract_deaths():

    result = extract_casualty_fields(
        make_document("Deaths: 0")
    )

    assert result["deaths"].value == 0


def test_extract_injuries():

    result = extract_casualty_fields(
        make_document("Injuries: 2")
    )

    assert result["injuries"].value == 2


def test_missing_values():

    result = extract_casualty_fields(
        make_document("Road accident reported.")
    )

    assert all(
        field.value is None
        for field in result.values()
    )


def test_invalid_age():

    result = extract_casualty_fields(
        make_document("Victim Age: 150")
    )

    assert result["victim_age"].value is None


def test_invalid_gender():

    result = extract_casualty_fields(
        make_document("Victim Gender: Unknown")
    )

    assert result["victim_gender"].value is None


def test_conflicting_values():

    result = extract_casualty_fields(
        make_document(
            "Injuries: 2\nInjuries: 3"
        )
    )

    assert result["injuries"].value is None


def test_evidence():

    result = extract_casualty_fields(
        make_document("Victim Age: 32")
    )

    assert result["victim_age"].evidence

    assert (
        result["victim_age"].evidence[0].page_number
        == 1
    )


def test_hindi_age():

    result = extract_casualty_fields(
        make_document("पीड़ित की आयु: ३२")
    )

    assert result["victim_age"].value == 32


def test_hindi_gender():

    result = extract_casualty_fields(
        make_document("पीड़ित का लिंग: महिला")
    )

    assert result["victim_gender"].value == "female"


def test_hindi_injuries():

    result = extract_casualty_fields(
        make_document("घायलों की संख्या: २")
    )

    assert result["injuries"].value == 2


def test_full_extractor_integration():

    document = make_document(
        "Road accident reported.\n"
        "FIR Number: 123/2026\n"
        "Victim Age: 32\n"
        "Injuries: 2"
    )

    result = extract_accident_record(document)

    assert result.fir_number.value == "123/2026"
    assert result.victim_age.value == 32
    assert result.injuries.value == 2


def test_requires_verification():

    result = extract_casualty_fields(
        make_document("Victim Age: 32")
    )

    assert result["victim_age"].verified is False
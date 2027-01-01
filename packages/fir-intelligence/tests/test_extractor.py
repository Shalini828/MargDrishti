from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.extractor import (
    extract_accident_record
)


def make_document(text):

    return ExtractedDocument(
        filename="synthetic_fir.pdf",
        total_pages=1,
        pages=[
            ExtractedPage(
                page_number=1,
                text=text
            )
        ]
    )


SAMPLE_FIR = """
Synthetic road accident report.
FIR Number: 123/2026
Police Station: Example Police Station
Accident Date: 15/12/2026
Accident Time: 14:30
Accident Location: Example Road, Delhi
Vehicles Involved: Truck and Car
Legal Sections: BNS 281
Accident Description: A vehicle collision was reported.
"""


def test_fir_number():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert result.fir_number.value == "123/2026"


def test_police_station():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert result.police_station.value == (
        "Example Police Station"
    )


def test_accident_date():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert result.accident_date.value == "2026-12-15"


def test_accident_time():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert result.accident_time.value == "14:30"


def test_accident_location():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert result.accident_location.value == (
        "Example Road, Delhi"
    )


def test_vehicle_types():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert set(result.vehicle_types.value) == {
        "truck", "car"
    }


def test_legal_sections():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert "BNS 281" in result.legal_sections.value


def test_missing_information():

    result = extract_accident_record(
        make_document("A road accident was reported.")
    )

    assert result.accident_location.value is None
    assert result.victim_age.value is None


def test_field_evidence():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert result.fir_number.evidence
    assert result.fir_number.evidence[0].page_number == 1


def test_verification_pending():

    result = extract_accident_record(
        make_document(SAMPLE_FIR)
    )

    assert result.verification_status == "pending"
    assert result.fir_number.verified is False


def test_non_accident_document():

    result = extract_accident_record(
        make_document("A mobile phone theft was reported.")
    )

    assert result.fir_number.value is None
    assert result.warnings


def test_invalid_date():

    result = extract_accident_record(
        make_document(
            "Road accident reported.\n"
            "Accident Date: 32/15/2026"
        )
    )

    assert result.accident_date.value is None


def test_hindi_extraction():

    result = extract_accident_record(
        make_document(
            "सड़क दुर्घटना की सूचना प्राप्त हुई।\n"
            "एफआईआर संख्या: १२३/२०२६\n"
            "दुर्घटना स्थल: दिल्ली\n"
            "शामिल वाहन: ट्रक और कार"
        )
    )

    assert result.fir_number.value == "123/2026"
    assert result.accident_location.value == "दिल्ली"

    assert set(result.vehicle_types.value) == {
        "truck", "car"
    }
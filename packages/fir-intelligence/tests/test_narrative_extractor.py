from fir_intelligence.models import (
    ExtractedDocument,
    ExtractedPage
)

from fir_intelligence.narrative_extractor import (
    extract_narrative_location,
    extract_narrative_vehicles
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


def test_narrative_location():

    result = extract_narrative_location(
        make_document(
            "A road accident occurred near Sample Market."
        )
    )

    assert result.value == "Sample Market"


def test_narrative_vehicles():

    result = extract_narrative_vehicles(
        make_document(
            "A car and a bus were involved."
        )
    )

    assert result.value == ["bus", "car"]


def test_collision_vehicles():

    result = extract_narrative_vehicles(
        make_document(
            "A truck collided with a car."
        )
    )

    assert result.value == ["car", "truck"]


def test_missing_location():

    result = extract_narrative_location(
        make_document("Road accident reported.")
    )

    assert result.value is None


def test_missing_vehicles():

    result = extract_narrative_vehicles(
        make_document("Road accident reported.")
    )

    assert result.value is None


def test_location_evidence():

    result = extract_narrative_location(
        make_document(
            "A road accident occurred near Sample Market."
        )
    )

    assert result.evidence
    assert result.evidence[0].page_number == 1


def test_conflicting_locations():

    result = extract_narrative_location(
        make_document(
            "A road accident occurred near Sample Market. "
            "A road accident occurred near Example Road."
        )
    )

    assert result.value is None


def test_negated_vehicles():

    result = extract_narrative_vehicles(
        make_document(
            "A truck was not involved."
        )
    )

    assert result.value is None


def test_hindi_location():

    result = extract_narrative_location(
        make_document(
            "सड़क दुर्घटना उदाहरण बाजार के पास हुई।"
        )
    )

    assert result.value == "उदाहरण बाजार"


def test_hindi_vehicles():

    result = extract_narrative_vehicles(
        make_document(
            "कार और बस शामिल थे।"
        )
    )

    assert result.value == ["bus", "car"]


def test_full_narrative_extraction():

    document = make_document(
        "A road accident occurred near Sample Market. "
        "A car and a bus were involved."
    )

    result = extract_accident_record(document)

    assert result.accident_location.value == (
        "Sample Market"
    )

    assert result.vehicle_types.value == [
        "bus", "car"
    ]


def test_requires_review():

    result = extract_narrative_location(
        make_document(
            "A road accident occurred near Sample Market."
        )
    )

    assert result.verified is False
    assert result.confidence == "low"

def test_location_outside():

    result = extract_narrative_location(
        make_document(
            "A road accident occurred outside Example School."
        )
    )

    assert result.value == "Example School"


def test_location_opposite():

    result = extract_narrative_location(
        make_document(
            "A road accident happened opposite Sample Hospital."
        )
    )

    assert result.value == "Sample Hospital"


def test_location_in_front_of():

    result = extract_narrative_location(
        make_document(
            "A road accident occurred in front of Example Bank."
        )
    )

    assert result.value == "Example Bank"


def test_location_beside():

    result = extract_narrative_location(
        make_document(
            "A road accident happened beside Sample Park."
        )
    )

    assert result.value == "Sample Park"


def test_hindi_location_outside():

    result = extract_narrative_location(
        make_document(
            "सड़क दुर्घटना उदाहरण विद्यालय के बाहर हुई।"
        )
    )

    assert result.value == "उदाहरण विद्यालय"


def test_hindi_location_in_front():

    result = extract_narrative_location(
        make_document(
            "सड़क दुर्घटना उदाहरण बैंक के सामने हुई।"
        )
    )

    assert result.value == "उदाहरण बैंक"
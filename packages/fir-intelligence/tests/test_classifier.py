from fir_intelligence.classifier import classify_fir


def test_english_accident():
    result = classify_fir(
        "A road accident was reported."
    )

    assert result.category == "road_accident"


def test_hindi_accident():
    result = classify_fir(
        "सड़क दुर्घटना की सूचना प्राप्त हुई।"
    )

    assert result.category == "road_accident"


def test_vehicle_collision():
    result = classify_fir(
        "A truck collided with a car."
    )

    assert result.category == "road_accident"


def test_non_accident():
    result = classify_fir(
        "A mobile phone theft was reported."
    )

    assert result.category == "non_accident"


def test_hindi_non_accident():
    result = classify_fir(
        "मोबाइल फोन की चोरी हुई।"
    )

    assert result.category == "non_accident"


def test_uncertain():
    result = classify_fir(
        "An incident was reported."
    )

    assert result.category == "uncertain"


def test_empty_document():
    result = classify_fir("")

    assert result.category == "uncertain"


def test_evidence():
    result = classify_fir(
        "A road accident was reported."
    )

    assert len(result.evidence) > 0
    assert "road accident" in result.matched_keywords


def test_negation():
    result = classify_fir(
        "No road accident was reported."
    )

    assert result.category == "uncertain"


def test_conflicting_information():
    result = classify_fir(
        "A road accident and theft were reported."
    )

    assert result.category == "uncertain"


def test_human_review_required():
    result = classify_fir(
        "A road accident occurred."
    )

    assert result.requires_review is True


def test_vehicle_theft():
    result = classify_fir(
        "A car was stolen."
    )

    assert result.category == "non_accident"
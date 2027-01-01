from fir_intelligence.normalizer import (
    normalize_text,
    detect_language,
    split_sentences
)


def test_extra_spaces():
    assert normalize_text(
        "Road   accident"
    ) == "Road accident"


def test_hindi_digits():
    assert normalize_text(
        "एफआईआर संख्या १२३"
    ) == "एफआईआर संख्या 123"


def test_empty_text():
    assert normalize_text("") == ""


def test_english_language():
    assert detect_language(
        "Road accident"
    ) == "en"


def test_hindi_language():
    assert detect_language(
        "सड़क दुर्घटना"
    ) == "hi"


def test_mixed_language():
    assert detect_language(
        "FIR सड़क दुर्घटना"
    ) == "mixed"


def test_unknown_language():
    assert detect_language("123") == "unknown"


def test_sentence_splitting():
    sentences = split_sentences(
        "Road accident reported. "
        "वाहन की टक्कर हुई।"
    )

    assert len(sentences) == 2
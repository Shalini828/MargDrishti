from PIL import Image

from fir_intelligence.ocr import (
    preprocess_image,
    extract_image_text,
    get_available_languages
)


def test_preprocess_image():

    image = Image.new(
        "RGB",
        (500, 200),
        "white"
    )

    processed = preprocess_image(image)

    assert processed.mode == "L"
    assert processed.size == (500, 200)


def test_available_languages():

    languages = get_available_languages()

    assert "eng" in languages
    assert "hin" in languages


def test_blank_image():

    image = Image.new(
        "RGB",
        (500, 200),
        "white"
    )

    text, confidence = extract_image_text(image)

    assert text == ""
    assert confidence is None


def test_ocr_english_text():

    import pymupdf

    with pymupdf.open() as doc:

        page = doc.new_page()

        page.insert_text(
            (50, 100),
            "Synthetic road accident report",
            fontsize=22
        )

        pixmap = page.get_pixmap(
            dpi=300,
            colorspace=pymupdf.csRGB
        )

        image = Image.frombytes(
            "RGB",
            (pixmap.width, pixmap.height),
            pixmap.samples
        )

        text, confidence = extract_image_text(
            image,
            language="eng"
        )

    assert "accident" in text.lower()
    assert confidence is not None
    assert 0 <= confidence <= 100
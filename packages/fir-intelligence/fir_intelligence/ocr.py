import os
import shutil
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image, ImageOps
from pytesseract import Output


def configure_tesseract() -> None:
    custom_path = os.getenv("TESSERACT_CMD")

    if custom_path:
        pytesseract.pytesseract.tesseract_cmd = custom_path
        return

    installed_path = shutil.which("tesseract")

    if installed_path:
        pytesseract.pytesseract.tesseract_cmd = installed_path
        return

    windows_path = Path(
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    if windows_path.is_file():
        pytesseract.pytesseract.tesseract_cmd = str(
            windows_path
        )
        return

    raise RuntimeError("Tesseract OCR is not installed.")


def get_available_languages() -> list[str]:
    configure_tesseract()
    return pytesseract.get_languages(config="")


def preprocess_image(image: Image.Image) -> Image.Image:
    image = ImageOps.grayscale(image)
    image = ImageOps.autocontrast(image)

    return image


def extract_image_text(
    image: Image.Image,
    language: str = "eng+hin"
) -> tuple[str, float | None]:

    configure_tesseract()

    processed_image = preprocess_image(image)

    data = pytesseract.image_to_data(
        processed_image,
        lang=language,
        config="--oem 3 --psm 3",
        output_type=Output.DICT,
        timeout=60
    )

    lines = {}
    confidence_scores = []

    for index, word in enumerate(data["text"]):

        word = word.strip()

        if not word:
            continue

        confidence = float(data["conf"][index])

        line_key = (
            data["block_num"][index],
            data["par_num"][index],
            data["line_num"][index]
        )

        lines.setdefault(line_key, []).append(word)

        if confidence >= 0:
            confidence_scores.append(confidence)

    text = "\n".join(
        " ".join(words)
        for words in lines.values()
    )

    average_confidence = (
        round(
            sum(confidence_scores)
            / len(confidence_scores),
            2
        )
        if confidence_scores
        else None
    )

    return text.strip(), average_confidence


def extract_page_ocr(
    page: pymupdf.Page,
    language: str = "eng+hin",
    dpi: int = 300
) -> tuple[str, float | None]:

    if not 72 <= dpi <= 400:
        raise ValueError("OCR DPI must be between 72 and 400.")

    scale = dpi / 72

    if page.rect.width * page.rect.height * scale**2 > 25_000_000:
        raise ValueError("Page exceeds OCR image size limit.")

    pixmap = page.get_pixmap(
        dpi=dpi,
        colorspace=pymupdf.csRGB,
        alpha=False
    )

    image = Image.frombytes(
        "RGB",
        (pixmap.width, pixmap.height),
        pixmap.samples
    )

    return extract_image_text(
        image,
        language=language
    )
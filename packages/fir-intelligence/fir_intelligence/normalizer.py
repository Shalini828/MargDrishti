import re
import unicodedata


HINDI_DIGITS = str.maketrans(
    "०१२३४५६७८९",
    "0123456789"
)


def normalize_text(text: str) -> str:
    if not text:
        return ""

    text = unicodedata.normalize("NFC", text)

    text = text.translate(HINDI_DIGITS)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")
    text = text.replace("\u00ad", "")

    text = re.sub(r"[ \t]+", " ", text)

    text = "\n".join(
        line.strip()
        for line in text.splitlines()
    )

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def detect_language(text: str) -> str:
    hindi_count = len(
        re.findall(r"[\u0900-\u097F]", text)
    )

    english_count = len(
        re.findall(r"[a-zA-Z]", text)
    )

    if hindi_count and english_count:
        return "mixed"

    if hindi_count:
        return "hi"

    if english_count:
        return "en"

    return "unknown"


def split_sentences(text: str) -> list[str]:
    normalized = normalize_text(text)

    sentences = re.split(
        r"(?<=[.!?।])\s+|\n+",
        normalized
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]
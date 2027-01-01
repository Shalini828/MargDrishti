from datetime import date, time

from .models import ExtractedDocument
from .accident_models import SourceEvidence
from .normalizer import normalize_text


INTEGER_FIELDS = {
    "victim_age",
    "deaths",
    "injuries"
}

LIST_FIELDS = {
    "vehicle_types",
    "legal_sections"
}

TEXT_FIELDS = {
    "fir_number",
    "police_station",
    "accident_location",
    "victim_gender",
    "severity",
    "description"
}


def validate_value(field_name: str, value) -> bool:

    if value is None:
        return True

    if field_name in INTEGER_FIELDS:

        if type(value) is not int:
            return False

        if value < 0:
            return False

        if field_name == "victim_age":
            return value <= 120

        return True

    if field_name in LIST_FIELDS:

        return (
            isinstance(value, list)
            and bool(value)
            and all(
                isinstance(item, str)
                and bool(item.strip())
                for item in value
            )
        )

    if field_name == "accident_date":

        if not isinstance(value, str):
            return False

        try:
            parsed = date.fromisoformat(value)
            return parsed.isoformat() == value
        except ValueError:
            return False

    if field_name == "accident_time":

        if not isinstance(value, str):
            return False

        try:
            parsed = time.fromisoformat(value)
            return parsed.strftime("%H:%M") == value
        except ValueError:
            return False

    if field_name in TEXT_FIELDS:

        return (
            isinstance(value, str)
            and bool(value.strip())
        )

    return False


def validate_source(
    document: ExtractedDocument,
    page_number: int,
    source_text: str
) -> SourceEvidence | None:

    if type(page_number) is not int:
        return None

    if not isinstance(source_text, str):
        return None

    if not source_text.strip():
        return None

    for page in document.pages:

        if page.page_number != page_number:
            continue

        if source_text in page.text:

            return SourceEvidence(
                page_number=page_number,
                source_text=source_text,
                extraction_method=page.extraction_method
            )

    return None


def value_has_text_support(value, source_text: str) -> bool:

    source = normalize_text(source_text).casefold()

    if isinstance(value, list):

        return all(
            normalize_text(item).casefold() in source
            for item in value
        )

    if type(value) is int:

        import re

        return bool(
            re.search(
                rf"(?<!\d){value}(?!\d)",
                source
            )
        )

    if isinstance(value, str):

        return normalize_text(value).casefold() in source

    return False
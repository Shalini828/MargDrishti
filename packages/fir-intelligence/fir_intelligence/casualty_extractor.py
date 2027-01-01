import re

from .models import ExtractedDocument
from .accident_models import ExtractedField
from .normalizer import normalize_text
from .evidence import find_evidence, determine_confidence


FIELD_PATTERNS = {
    "victim_age": (
        r"(?:Victim\s*Age|पीड़ित\s*की\s*आयु)"
        r"\s*[:\-]\s*(\d+)\b"
    ),
    "victim_gender": (
        r"(?:Victim\s*Gender|पीड़ित\s*का\s*लिंग)"
        r"\s*[:\-]\s*([^\n]+)"
    ),
    "severity": (
        r"(?:Accident\s*Severity|दुर्घटना\s*की\s*गंभीरता)"
        r"\s*[:\-]\s*([^\n]+)"
    ),
    "deaths": (
        r"(?:Deaths|Fatalities|मृतकों\s*की\s*संख्या)"
        r"\s*[:\-]\s*(\d+)\b"
    ),
    "injuries": (
        r"(?:Injuries|Injured|घायलों\s*की\s*संख्या)"
        r"\s*[:\-]\s*(\d+)\b"
    )
}


GENDER_MAPPING = {
    "male": "male",
    "female": "female",
    "पुरुष": "male",
    "महिला": "female",
    "other": "other",
    "अन्य": "other"
}


SEVERITY_MAPPING = {
    "minor": "minor",
    "serious": "serious",
    "fatal": "fatal",
    "हल्की": "minor",
    "गंभीर": "serious",
    "घातक": "fatal"
}


def normalize_value(field_name, raw_value):

    raw_value = raw_value.strip().casefold()

    if field_name in {
        "victim_age",
        "deaths",
        "injuries"
    }:

        try:
            value = int(raw_value)
        except ValueError:
            return None

        if value < 0:
            return None

        if field_name == "victim_age" and value > 120:
            return None

        return value

    if field_name == "victim_gender":
        return GENDER_MAPPING.get(raw_value)

    if field_name == "severity":
        return SEVERITY_MAPPING.get(raw_value)

    return None


def extract_casualty_fields(
    document: ExtractedDocument
) -> dict:

    text = normalize_text(document.full_text)

    results = {}

    for field_name, pattern in FIELD_PATTERNS.items():

        results[field_name] = ExtractedField()

        matches = list(
            re.finditer(
                pattern,
                text,
                flags=re.IGNORECASE
            )
        )

        if not matches:
            continue

        values = [
            normalize_value(
                field_name,
                match.group(1)
            )
            for match in matches
        ]

        if any(value is None for value in values):
            continue

        if len(set(values)) != 1:
            continue

        evidence = []

        for match in matches:

            evidence.extend(
                find_evidence(
                    document,
                    match.group(0)
                )
            )

        if not evidence:
            continue

        results[field_name] = ExtractedField(
            value=values[0],
            evidence=evidence,
            confidence=determine_confidence(evidence),
            verified=False
        )

    return results
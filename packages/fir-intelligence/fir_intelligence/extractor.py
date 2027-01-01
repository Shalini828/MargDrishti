import re
from datetime import datetime
from .casualty_extractor import extract_casualty_fields
from .models import ExtractedDocument
from .narrative_extractor import (
    extract_narrative_location,
    extract_narrative_vehicles
)

from .accident_models import (
    AccidentRecord,
    ExtractedField
)

from .classifier import classify_fir
from .normalizer import normalize_text

from .evidence import (
    find_evidence,
    determine_confidence
)


FIELD_PATTERNS = {

    "fir_number": (
        r"(?:FIR\s*(?:No\.?|Number)|"
        r"एफआईआर\s*संख्या|"
        r"प्राथमिकी\s*संख्या)"
        r"\s*[:\-]?\s*"
        r"(\d+(?:/\d{4})?)"
    ),

    "police_station": (
        r"(?:Police\s*Station|थाना)"
        r"\s*[:\-]\s*([^\n]+)"
    ),

    "accident_date": (
        r"(?:Accident\s*Date|"
        r"Date\s*of\s*Accident|"
        r"दुर्घटना\s*की\s*तिथि|"
        r"दुर्घटना\s*दिनांक)"
        r"\s*[:\-]?\s*"
        r"(\d{1,2}[-/]\d{1,2}[-/]\d{4}"
        r"|\d{4}-\d{2}-\d{2})"
    ),

    "accident_time": (
        r"(?:Accident\s*Time|"
        r"Time\s*of\s*Accident|"
        r"दुर्घटना\s*का\s*समय)"
        r"\s*[:\-]?\s*"
        r"(\d{1,2}:\d{2}(?:\s*[AP]M)?)"
    ),

    "accident_location": (
        r"(?:Accident\s*Location|"
        r"Place\s*of\s*Accident|"
        r"दुर्घटना\s*स्थल|"
        r"घटनास्थल)"
        r"\s*[:\-]\s*([^\n]+)"
    ),

    "description": (
        r"(?:Accident\s*Description|"
        r"दुर्घटना\s*का\s*विवरण)"
        r"\s*[:\-]\s*([^\n]+)"
    )
}


VEHICLE_MAPPING = {

    "car": ["car", "कार"],

    "truck": ["truck", "ट्रक"],

    "bus": ["bus", "बस"],

    "motorcycle": [
        "motorcycle",
        "motorbike",
        "मोटरसाइकिल"
    ],

    "tractor": ["tractor", "ट्रैक्टर"],

    "auto_rickshaw": [
        "auto rickshaw",
        "ऑटो रिक्शा"
    ],

    "bicycle": ["bicycle", "साइकिल"],

    "scooter": ["scooter", "स्कूटर"]
}


def build_field(
    document: ExtractedDocument,
    value,
    source_query: str
) -> ExtractedField:

    evidence = find_evidence(
        document,
        source_query
    )

    if not evidence:
        return ExtractedField()

    return ExtractedField(
        value=value,
        evidence=evidence,
        confidence=determine_confidence(evidence)
    )


def extract_pattern(
    document: ExtractedDocument,
    pattern: str
) -> ExtractedField:

    text = normalize_text(document.full_text)

    match = re.search(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    if not match:
        return ExtractedField()

    value = match.group(1).strip()

    return build_field(
        document,
        value,
        match.group(0)
    )


def normalize_date(value: str) -> str | None:

    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y-%m-%d"
    ]

    for date_format in formats:

        try:
            return datetime.strptime(
                value,
                date_format
            ).date().isoformat()

        except ValueError:
            continue

    return None


def normalize_time(value: str) -> str | None:

    value = value.upper().strip()

    for time_format in ["%H:%M", "%I:%M %p", "%I:%M%p"]:

        try:
            return datetime.strptime(
                value,
                time_format
            ).strftime("%H:%M")

        except ValueError:
            continue

    return None


def extract_vehicles(
    document: ExtractedDocument
) -> ExtractedField:

    pattern = (
        r"(?:Vehicles?\s*Involved|"
        r"शामिल\s*वाहन)"
        r"\s*[:\-]\s*([^\n]+)"
    )

    field = extract_pattern(
        document,
        pattern
    )

    if field.value is None:
        return ExtractedField()

    vehicles = []

    for vehicle, aliases in VEHICLE_MAPPING.items():

        for alias in aliases:

            if re.search(
                r"(?<!\w)"
                + re.escape(alias)
                + r"(?!\w)",
                field.value,
                flags=re.IGNORECASE
            ):

                vehicles.append(vehicle)
                break

    if not vehicles:
        return ExtractedField()

    return ExtractedField(
        value=vehicles,
        evidence=field.evidence,
        confidence=field.confidence
    )


def extract_legal_sections(
    document: ExtractedDocument
) -> ExtractedField:

    text = normalize_text(document.full_text)

    pattern = (
        r"\b(?:IPC|BNS)\s*"
        r"(?:Section\s*)?"
        r"\d+[A-Za-z]?"
        r"(?:\(\d+\))?"
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    if not matches:
        return ExtractedField()

    sections = []
    evidence = []

    for match in matches:

        supporting = find_evidence(
            document,
            match
        )

        if supporting:

            sections.append(match.upper())
            evidence.extend(supporting)

    if not sections:
        return ExtractedField()

    return ExtractedField(
        value=list(dict.fromkeys(sections)),
        evidence=evidence,
        confidence=determine_confidence(evidence)
    )


def extract_accident_record(
    document: ExtractedDocument
) -> AccidentRecord:

    record = AccidentRecord(
        filename=document.filename,
        warnings=list(document.warnings)
    )

    classification = classify_fir(
        document.full_text
    )

    if classification.category != "road_accident":

        record.warnings.append(
            "Document requires accident classification review."
        )

        return record

    for field_name, pattern in FIELD_PATTERNS.items():

        setattr(
            record,
            field_name,
            extract_pattern(document, pattern)
        )

    if record.accident_date.value is not None:

        normalized = normalize_date(
            record.accident_date.value
        )

        if normalized is None:

            record.accident_date = ExtractedField()

            record.warnings.append(
                "Invalid accident date."
            )

        else:
            record.accident_date.value = normalized

    if record.accident_time.value is not None:

        normalized = normalize_time(
            record.accident_time.value
        )

        if normalized is None:

            record.accident_time = ExtractedField()

            record.warnings.append(
                "Invalid accident time."
            )

        else:
            record.accident_time.value = normalized

    record.vehicle_types = extract_vehicles(
        document
    )

    record.legal_sections = extract_legal_sections(
        document
    )

    casualty_fields = extract_casualty_fields(document)

    for field_name, field in casualty_fields.items():
        setattr(record, field_name, field)

    if record.accident_location.value is None:

        record.accident_location = (
            extract_narrative_location(document)
        )

    if record.vehicle_types.value is None:

        record.vehicle_types = (
            extract_narrative_vehicles(document)
        )

    return record
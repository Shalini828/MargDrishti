import re

from .models import ExtractedDocument
from .accident_models import ExtractedField
from .normalizer import normalize_text, split_sentences
from .evidence import find_evidence


LOCATION_PATTERNS = [
    r"\b(?:road accident|traffic accident|collision)"
    r"\s+(?:occurred|happened|took place)"
    r"\s+(?:in front of|outside|near|at|on|opposite|behind|beside)"
    r"\s+([^.!?\n]+)",

    r"सड़क दुर्घटना\s+([^।\n]+?)\s+के पास हुई",

    r"सड़क दुर्घटना\s+([^।\n]+?)\s+पर हुई",

    r"सड़क दुर्घटना\s+([^।\n]+?)\s+के सामने हुई",

    r"सड़क दुर्घटना\s+([^।\n]+?)\s+के बाहर हुई"
]


VEHICLES = {
    "car": ["car", "cars", "कार"],
    "truck": ["truck", "trucks", "ट्रक"],
    "bus": ["bus", "buses", "बस"],
    "motorcycle": [
        "motorcycle",
        "motorbike",
        "मोटरसाइकिल"
    ],
    "tractor": ["tractor", "ट्रैक्टर"],
    "scooter": ["scooter", "स्कूटर"],
    "bicycle": ["bicycle", "साइकिल"],
    "auto_rickshaw": [
        "auto rickshaw",
        "ऑटो रिक्शा"
    ]
}


INVOLVEMENT_PATTERN = (
    r"\b(?:was|were)\s+involved\b"
    r"|\b(?:collided|collision)\b"
    r"|शामिल थे|शामिल थी|टक्कर"
)


NEGATION_PATTERN = (
    r"\b(?:not|never|no|possibly|might|may)\b"
    r"|नहीं|संभवतः"
)


def extract_narrative_location(
    document: ExtractedDocument
) -> ExtractedField:

    candidates = []

    for sentence in split_sentences(document.full_text):

        if re.search(
            NEGATION_PATTERN,
            sentence,
            re.IGNORECASE
        ):
            continue

        for pattern in LOCATION_PATTERNS:

            match = re.search(
                pattern,
                sentence,
                re.IGNORECASE
            )

            if not match:
                continue

            location = match.group(1).strip()

            if not location or len(location) > 150:
                continue

            evidence = find_evidence(
                document,
                sentence
            )

            if evidence:
                candidates.append(
                    (location, evidence)
                )

    if not candidates:
        return ExtractedField()

    unique_locations = {
        normalize_text(value).casefold()
        for value, _ in candidates
    }

    if len(unique_locations) != 1:
        return ExtractedField()

    return ExtractedField(
        value=candidates[0][0],
        evidence=candidates[0][1],
        confidence="low",
        verified=False
    )


def extract_narrative_vehicles(
    document: ExtractedDocument
) -> ExtractedField:

    vehicles = set()
    evidence = []

    for sentence in split_sentences(
        document.full_text
    ):

        if re.search(
            NEGATION_PATTERN,
            sentence,
            re.IGNORECASE
        ):
            continue

        if not re.search(
            INVOLVEMENT_PATTERN,
            sentence,
            re.IGNORECASE
        ):
            continue

        matched = set()

        for vehicle, aliases in VEHICLES.items():

            for alias in aliases:

                pattern = (
                    r"(?<!\w)"
                    + re.escape(alias)
                    + r"(?!\w)"
                )

                if re.search(
                    pattern,
                    sentence,
                    re.IGNORECASE
                ):

                    matched.add(vehicle)
                    break

        if not matched:
            continue

        supporting = find_evidence(
            document,
            sentence
        )

        if supporting:
            vehicles.update(matched)
            evidence.extend(supporting)

    if not vehicles:
        return ExtractedField()

    return ExtractedField(
        value=sorted(vehicles),
        evidence=evidence,
        confidence="low",
        verified=False
    )
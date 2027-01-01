import re
from typing import Literal

from pydantic import BaseModel, Field

from .normalizer import (
    normalize_text,
    detect_language,
    split_sentences
)


ACCIDENT_TERMS = [
    "road accident",
    "traffic accident",
    "motor vehicle accident",
    "road traffic collision",
    "vehicle collision",
    "hit and run",
    "सड़क दुर्घटना",
    "सड़क हादसा",
    "वाहन दुर्घटना",
    "सड़क दुर्घटनाग्रस्त"
]

VEHICLE_TERMS = [
    "car",
    "truck",
    "bus",
    "motorcycle",
    "vehicle",
    "tractor",
    "कार",
    "ट्रक",
    "बस",
    "मोटरसाइकिल",
    "वाहन",
    "ट्रैक्टर"
]

COLLISION_TERMS = [
    "collision",
    "collided",
    "crashed",
    "hit",
    "overturned",
    "टक्कर",
    "भिड़ंत",
    "पलट गई",
    "पलट गया"
]

NON_ACCIDENT_TERMS = [
    "theft",
    "burglary",
    "robbery",
    "cyber fraud",
    "stolen",
    "चोरी",
    "डकैती",
    "धोखाधड़ी"
]

NEGATION_TERMS = [
    "no road accident",
    "not a road accident",
    "no traffic accident",
    "सड़क दुर्घटना नहीं",
    "कोई सड़क दुर्घटना नहीं"
]


class ClassificationResult(BaseModel):
    category: Literal[
        "road_accident",
        "non_accident",
        "uncertain"
    ]

    language: str

    rule_score: int = Field(ge=0)

    matched_keywords: list[str] = Field(
        default_factory=list
    )

    evidence: list[str] = Field(
        default_factory=list
    )

    requires_review: bool = True


def contains_term(text: str, term: str) -> bool:
    pattern = (
        r"(?<!\w)"
        + re.escape(term.casefold())
        + r"(?!\w)"
    )

    return bool(
        re.search(pattern, text.casefold())
    )


def find_matches(
    text: str,
    terms: list[str]
) -> list[str]:

    return [
        term
        for term in terms
        if contains_term(text, term)
    ]


def classify_fir(text: str) -> ClassificationResult:

    normalized = normalize_text(text)
    language = detect_language(normalized)

    accident = find_matches(
        normalized, ACCIDENT_TERMS
    )

    vehicles = find_matches(
        normalized, VEHICLE_TERMS
    )

    collisions = find_matches(
        normalized, COLLISION_TERMS
    )

    non_accident = find_matches(
        normalized, NON_ACCIDENT_TERMS
    )

    negations = find_matches(
        normalized, NEGATION_TERMS
    )

    score = (
        5 * len(accident)
        + len(vehicles)
        + 2 * len(collisions)
    )

    matched = list(dict.fromkeys(
        accident
        + vehicles
        + collisions
        + non_accident
        + negations
    ))

    evidence = [
        sentence
        for sentence in split_sentences(normalized)
        if any(
            contains_term(sentence, term)
            for term in matched
        )
    ]

    if negations:
        category = "uncertain"

    elif non_accident and (
        accident or (vehicles and collisions)
    ):
        category = "uncertain"

    elif accident or (vehicles and collisions):
        category = "road_accident"

    elif non_accident:
        category = "non_accident"

    else:
        category = "uncertain"

    return ClassificationResult(
        category=category,
        language=language,
        rule_score=score,
        matched_keywords=matched,
        evidence=evidence[:10],
        requires_review=True
    )
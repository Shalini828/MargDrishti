from .models import ExtractedDocument
from .accident_models import AccidentRecord

from .classifier import classify_fir
from .extractor import extract_accident_record
from .llm_extractor import extract_with_llm
from .llm_client import LLMClient
from .prompts import EXTRACTION_FIELDS


def hybrid_extract(
    document: ExtractedDocument,
    client: LLMClient | None = None
) -> AccidentRecord:

    rule_result = extract_accident_record(document)

    classification = classify_fir(
        document.full_text
    )

    if classification.category != "road_accident":
        return rule_result

    if client is None:
        return rule_result

    missing_fields = [
        name
        for name in EXTRACTION_FIELDS
        if getattr(rule_result, name).value is None
    ]

    if not missing_fields:
        return rule_result

    ai_result = extract_with_llm(
        document,
        client
    )

    for field_name in EXTRACTION_FIELDS:

        rule_field = getattr(
            rule_result,
            field_name
        )

        ai_field = getattr(
            ai_result,
            field_name
        )

        if ai_field.value is None:
            continue

        if rule_field.value is None:

            setattr(
                rule_result,
                field_name,
                ai_field
            )

        elif rule_field.value != ai_field.value:

            rule_result.warnings.append(
                f"Conflicting extraction for {field_name}. "
                "Manual review required."
            )

            rule_field.confidence = "low"

    rule_result.warnings = list(dict.fromkeys(
        rule_result.warnings + ai_result.warnings
    ))

    return rule_result
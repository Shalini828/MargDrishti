from .models import ExtractedDocument

from .accident_models import (
    AccidentRecord,
    ExtractedField
)

from .llm_client import LLMClient

from .prompts import (
    EXTRACTION_FIELDS,
    build_extraction_prompt
)

from .validator import (
    validate_value,
    validate_source,
    value_has_text_support
)


def extract_with_llm(
    document: ExtractedDocument,
    client: LLMClient
) -> AccidentRecord:

    record = AccidentRecord(
        filename=document.filename,
        warnings=list(document.warnings)
    )

    prompt = build_extraction_prompt(document)

    try:
        response = client.generate(prompt)

        if not isinstance(response, dict):
            raise ValueError("Invalid response format.")

    except Exception:

        record.warnings.append(
            "AI extraction unavailable. Manual review required."
        )

        return record

    for field_name in EXTRACTION_FIELDS:

        candidate = response.get(field_name)

        if not isinstance(candidate, dict):
            continue

        value = candidate.get("value")

        if value is None:
            continue

        if not validate_value(field_name, value):

            record.warnings.append(
                f"Invalid AI value for {field_name}."
            )

            continue

        evidence = validate_source(
            document,
            candidate.get("page_number"),
            candidate.get("source_text")
        )

        if evidence is None:

            record.warnings.append(
                f"Unsupported AI evidence for {field_name}."
            )

            continue

        if not value_has_text_support(
            value,
            evidence.source_text
        ):

            record.warnings.append(
                f"AI value requires additional validation: "
                f"{field_name}."
            )

            continue

        field = ExtractedField(
            value=value,
            evidence=[evidence],
            confidence="low",
            verified=False
        )

        setattr(record, field_name, field)

    return record
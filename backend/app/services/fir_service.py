from datetime import date, time
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from fir_intelligence import analyze_fir

from backend.app.models import (
    FIRDocument,
    AccidentRecord,
    FieldEvidence,
)


EXTRACTION_FIELDS = (
    "fir_number",
    "police_station",
    "accident_date",
    "accident_time",
    "accident_location",
    "vehicle_types",
    "victim_age",
    "victim_gender",
    "severity",
    "deaths",
    "injuries",
    "legal_sections",
    "description",
)


def calculate_file_hash(file_path: str | Path) -> str:
    digest = sha256()

    with Path(file_path).open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def find_fir_by_hash(
    db: Session,
    file_hash: str,
) -> FIRDocument | None:

    statement = select(FIRDocument).where(
        FIRDocument.file_hash == file_hash
    )

    return db.execute(statement).scalar_one_or_none()


def get_fir(
    db: Session,
    fir_id: UUID,
) -> FIRDocument | None:

    return db.get(FIRDocument, fir_id)


def get_accident_record(
    db: Session,
    fir_id: UUID,
) -> AccidentRecord | None:

    statement = select(AccidentRecord).where(
        AccidentRecord.fir_id == fir_id
    )

    return db.execute(statement).scalar_one_or_none()


def get_field_evidence(
    db: Session,
    accident_id: UUID,
) -> list[FieldEvidence]:

    statement = (
        select(FieldEvidence)
        .where(FieldEvidence.accident_id == accident_id)
        .order_by(
            FieldEvidence.field_name,
            FieldEvidence.page_number,
        )
    )

    return list(db.scalars(statement).all())


def list_firs(
    db: Session,
    limit: int = 20,
    offset: int = 0,
) -> list[FIRDocument]:

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")

    if offset < 0:
        raise ValueError("Offset cannot be negative")

    statement = (
        select(FIRDocument)
        .order_by(
            FIRDocument.created_at.desc(),
            FIRDocument.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def process_and_store_fir(
    db: Session,
    file_path: str | Path,
    original_filename: str | None = None,
) -> FIRDocument:

    path = Path(file_path)

    if not path.is_file():
        raise ValueError("FIR file does not exist")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported")

    if path.stat().st_size > 20 * 1024 * 1024:
        raise ValueError("PDF exceeds the 20 MB limit")

    file_hash = calculate_file_hash(path)

    existing = find_fir_by_hash(db, file_hash)

    if existing is not None:
        return existing

    result = analyze_fir(path)

    filename = (
        original_filename or path.name
    ).replace("\\", "/").split("/")[-1]

    document = FIRDocument(
        filename=filename[:255],
        file_hash=file_hash,
        total_pages=result.metadata.total_pages,
        language=result.classification.language,
        classification=result.classification.category,
        processing_status=result.status,
        processing_metadata=result.metadata.model_dump(
            mode="json"
        ),
        warnings=list(result.warnings),
    )

    db.add(document)
    db.flush()

    if (
        result.classification.category != "road_accident"
        or result.accident_record is None
    ):
        return document

    extracted = result.accident_record

    values = {
        field_name: getattr(extracted, field_name).value
        for field_name in EXTRACTION_FIELDS
    }

    if values["accident_date"] is not None:
        values["accident_date"] = date.fromisoformat(
            values["accident_date"]
        )

    if values["accident_time"] is not None:
        values["accident_time"] = time.fromisoformat(
            values["accident_time"]
        )

    payload = extracted.model_dump(mode="json")
    payload["filename"] = filename[:255]

    accident = AccidentRecord(
        fir_id=document.id,
        **values,
        verification_status="pending",
        extraction_payload=payload,
    )

    db.add(accident)
    db.flush()

    for field_name in EXTRACTION_FIELDS:
        field = getattr(extracted, field_name)

        for source in field.evidence:
            evidence = FieldEvidence(
                accident_id=accident.id,
                field_name=field_name,
                page_number=source.page_number,
                source_text=source.source_text,
                extraction_method=source.extraction_method,
                confidence=field.confidence,
                verified=False,
            )

            db.add(evidence)

    db.flush()

    return document
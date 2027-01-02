from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
)
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.models import FIRDocument
from backend.app.schemas.fir import (
    FIRDocumentResponse,
    FIRDetailResponse,
    FIRListResponse,
    FieldEvidenceResponse,
)
from backend.app.services.fir_service import (
    calculate_file_hash,
    find_fir_by_hash,
    process_and_store_fir,
    get_fir,
    get_accident_record,
    get_field_evidence,
    list_firs,
)


router = APIRouter(
    prefix="/api/firs",
    tags=["FIR Intelligence"],
)

MAX_FILE_SIZE = 20 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024


@router.post(
    "/upload",
    response_model=FIRDetailResponse,
)
def upload_fir(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    filename = file.filename or ""

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are supported",
        )

    try:
        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "upload.pdf"

            total_size = 0

            with path.open("wb") as destination:
                while True:
                    chunk = file.file.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    total_size += len(chunk)

                    if total_size > MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail="PDF exceeds the 20 MB limit",
                        )

                    destination.write(chunk)

            if total_size == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded PDF is empty",
                )

            file_hash = calculate_file_hash(path)

            try:
                document = process_and_store_fir(
                    db,
                    path,
                    original_filename=filename,
                )

                db.commit()

            except IntegrityError:
                db.rollback()

                document = find_fir_by_hash(
                    db,
                    file_hash,
                )

                if document is None:
                    raise HTTPException(
                        status_code=409,
                        detail="Database integrity conflict",
                    )

            db.refresh(document)

            accident = get_accident_record(
                db,
                document.id,
            )

            return {
                "document": document,
                "accident": accident,
            }

    except ValueError:
        db.rollback()

        raise HTTPException(
            status_code=422,
            detail="Invalid or unsupported PDF",
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Database operation failed",
        )

    finally:
        file.file.close()


@router.get(
    "",
    response_model=FIRListResponse,
)
def retrieve_firs(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    documents = list_firs(
        db,
        limit=limit,
        offset=offset,
    )

    total = db.scalar(
        select(func.count()).select_from(FIRDocument)
    )

    return {
        "items": documents,
        "limit": limit,
        "offset": offset,
        "total": total or 0,
    }


@router.get(
    "/{fir_id}",
    response_model=FIRDetailResponse,
)
def retrieve_fir(
    fir_id: UUID,
    db: Session = Depends(get_db),
):
    document = get_fir(db, fir_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="FIR not found",
        )

    accident = get_accident_record(db, fir_id)

    return {
        "document": document,
        "accident": accident,
    }


@router.get(
    "/{fir_id}/evidence",
    response_model=list[FieldEvidenceResponse],
)
def retrieve_fir_evidence(
    fir_id: UUID,
    db: Session = Depends(get_db),
):
    document = get_fir(db, fir_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="FIR not found",
        )

    accident = get_accident_record(db, fir_id)

    if accident is None:
        return []

    return get_field_evidence(
        db,
        accident.id,
    )
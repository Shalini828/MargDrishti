from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.db.session import get_db

from backend.app.schemas.fir import (
    AccidentRecordResponse,
)

from backend.app.schemas.verification import (
    FieldVerificationRequest,
    RecordDecisionRequest,
    VerificationHistoryResponse,
    VerificationStatusResponse,
)

from backend.app.services.verification_service import (
    verify_accident_field,
    approve_accident,
    reject_accident,
    get_verification_status,
    get_verification_history,
)


router = APIRouter(
    prefix="/api/firs",
    tags=["Human Verification"],
)


@router.patch(
    "/{fir_id}/verify",
    response_model=AccidentRecordResponse,
)
def verify_field_endpoint(
    fir_id: UUID,
    request: FieldVerificationRequest,
    db: Session = Depends(get_db),
):
    try:
        accident = verify_accident_field(
            db,
            fir_id=fir_id,
            field_name=request.field_name,
            value=request.value,
            reviewer_id=request.reviewer_id,
            reason=request.reason,
        )

        db.commit()
        db.refresh(accident)

        return accident

    except LookupError:
        db.rollback()
        raise HTTPException(
            status_code=404,
            detail="Accident record not found",
        )

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database operation failed",
        )


@router.post(
    "/{fir_id}/approve",
    response_model=AccidentRecordResponse,
)
def approve_endpoint(
    fir_id: UUID,
    request: RecordDecisionRequest,
    db: Session = Depends(get_db),
):
    try:
        accident = approve_accident(
            db,
            fir_id=fir_id,
            reviewer_id=request.reviewer_id,
            reason=request.reason,
        )

        db.commit()
        db.refresh(accident)

        return accident

    except LookupError:
        db.rollback()
        raise HTTPException(
            status_code=404,
            detail="Accident record not found",
        )

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database operation failed",
        )


@router.post(
    "/{fir_id}/reject",
    response_model=AccidentRecordResponse,
)
def reject_endpoint(
    fir_id: UUID,
    request: RecordDecisionRequest,
    db: Session = Depends(get_db),
):
    try:
        accident = reject_accident(
            db,
            fir_id=fir_id,
            reviewer_id=request.reviewer_id,
            reason=request.reason,
        )

        db.commit()
        db.refresh(accident)

        return accident

    except LookupError:
        db.rollback()
        raise HTTPException(
            status_code=404,
            detail="Accident record not found",
        )

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database operation failed",
        )


@router.get(
    "/{fir_id}/verification-status",
    response_model=VerificationStatusResponse,
)
def verification_status_endpoint(
    fir_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        return get_verification_status(
            db,
            fir_id,
        )

    except LookupError:
        raise HTTPException(
            status_code=404,
            detail="Accident record not found",
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database operation failed",
        )


@router.get(
    "/{fir_id}/verification-history",
    response_model=list[VerificationHistoryResponse],
)
def verification_history_endpoint(
    fir_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        return get_verification_history(
            db,
            fir_id,
        )

    except LookupError:
        raise HTTPException(
            status_code=404,
            detail="Accident record not found",
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database operation failed",
        )
# MargDrishti — FIR Intelligence Integration Guide

## 1. Overview

The FIR Intelligence module processes digital and scanned
FIR PDFs and converts unstructured police reports into
structured road accident records.

The module supports:

- Digital PDF text extraction
- English and Hindi OCR
- Road accident classification
- Multilingual text normalization
- Structured accident information extraction
- Contextual narrative extraction
- Field-level source evidence
- Confidence indicators
- Missing-value handling
- Optional Gemini-assisted extraction
- Human verification and correction

## 2. Package Location

packages/fir-intelligence/

Python package name:

fir_intelligence

Python version: 3.11 or higher.

## 3. Installation

From the MargDrishti repository root:

```powershell
python -m pip install -e "./packages/fir-intelligence[dev]"
```

For OCR support, install Tesseract OCR with English
and Hindi language data.

Verify the available languages:

```python
from fir_intelligence.ocr import get_available_languages

print(get_available_languages())
```

Expected languages include eng and hin.

## 4. Unified Processing Interface

The backend should use analyze_fir() as the primary
entry point for FIR processing.

```python
from fir_intelligence import analyze_fir

result = analyze_fir(
    file_path="path/to/synthetic_fir.pdf",
    language="eng+hin"
)

response = result.model_dump(mode="json")
```

The module returns a Pydantic FIRProcessingResult object.

No database connection is required for offline processing.

## 5. Processing Pipeline

PDF Upload
    -> PDF Text Extraction
    -> OCR for Scanned Pages
    -> Text Normalization and Classification
    -> Structured Field Extraction
    -> Optional AI-Assisted Extraction
    -> Evidence Validation
    -> Human Verification
    -> Backend Database Storage

Database storage is handled by the backend team.

## 6. Extracted Fields

The accident record contains the following 13 fields:

1. fir_number
2. police_station
3. accident_date
4. accident_time
5. accident_location
6. vehicle_types
7. victim_age
8. victim_gender
9. severity
10. deaths
11. injuries
12. legal_sections
13. description

Each extracted field includes:

- value
- evidence
- confidence
- verified

Unknown or unsupported values are represented as null.

Missing casualty counts must not be interpreted as zero.

## 7. Classification Categories

- road_accident
- non_accident
- uncertain

Uncertain classifications require human review.

## 8. Processing Status

The unified service returns one of the following statuses:

- review_required
- non_accident
- uncertain
- incomplete

The incomplete status indicates that some document
pages could not be processed successfully.

## 9. Example Field Response

Illustrative synthetic response fragment:

```json
{
  "fir_number": {
    "value": "301/2026",
    "confidence": "high",
    "verified": false,
    "evidence": [
      {
        "page_number": 1,
        "source_text": "FIR Number: 301/2026",
        "extraction_method": "digital"
      }
    ]
  }
}
```

Confidence labels are heuristic indicators and are
not calibrated probabilities of correctness.

## 10. Processing Metadata

The service returns:

- total_pages
- ocr_processed_pages
- pending_ocr_pages
- average_ocr_confidence
- extracted_fields
- total_fields
- extraction_completeness
- extraction_mode

Extraction completeness measures the percentage of
non-null fields, not extraction accuracy.

Hybrid mode indicates that an AI client was supplied.
It does not guarantee successful external AI processing.

## 11. Human Verification

Available verification functions:

```python
from fir_intelligence.verification import (
    review_field,
    approve_record,
    reject_record,
    get_unverified_fields
)
```

Example field confirmation:

```python
review = review_field(
    record=result.accident_record,
    field_name="fir_number",
    value="301/2026",
    reviewer_id="demo-reviewer",
    reason="Confirmed against source document"
)

updated_record = review.record
```

The backend must persist the updated record and
verification change history.

Records must not be treated as verified until the
approval workflow has completed.

Reviewer identity must come from authenticated
backend context.

## 12. Proposed Backend API Contract

The following endpoints are proposed for coordination
with the backend team. They are not implemented by
the FIR intelligence package.

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | /api/firs/upload | Upload and process FIR |
| GET | /api/firs/{id} | Retrieve processed FIR |
| GET | /api/firs | List FIR records |
| PATCH | /api/firs/{id}/verify | Review extracted fields |
| POST | /api/firs/{id}/approve | Approve reviewed record |
| POST | /api/firs/{id}/reject | Reject record |

The backend team owns endpoint implementation,
authentication and database persistence.

## 13. Error Handling

The backend should handle:

- Missing PDF files
- Unsupported file formats
- Invalid or corrupted PDFs
- Password-protected PDFs
- PDF size limit violations
- PDF page limit violations
- OCR failures
- Missing OCR language data
- External AI provider failures
- Invalid verification requests

Current PDF processing limits:

- Maximum file size: 20 MB
- Maximum pages: 100

Recommended HTTP responses:

- 400: Invalid request or document
- 404: Record not found
- 413: File too large
- 422: Unsupported processing or verification input
- 500: Unexpected internal failure

Do not expose internal exception details to users.

Run blocking PDF and OCR processing in a worker
or thread pool rather than blocking the async API.

## 14. Optional Gemini Integration

The package provides a GeminiLLMClient adapter.

Offline extraction remains available without
external AI services.

An authorized project maintainer must configure and
verify the live provider integration separately.

Live Gemini connectivity has not yet been validated.

Only synthetic or appropriately authorized and
de-identified documents should be sent to external
AI services.

## 15. Privacy and Security

- Authenticate users before allowing FIR uploads.
- Restrict access to sensitive FIR records.
- Do not commit real FIR PDFs to GitHub.
- Do not commit API keys or credentials.
- Avoid logging sensitive FIR text.
- Use temporary files with controlled access.
- Remove temporary files after processing.
- Preserve source evidence and verification history.
- Treat document content as untrusted input.
- Do not infer legal responsibility from FIR text.
- Do not fabricate missing accident information.

## 16. Testing and Evaluation

Run from packages/fir-intelligence:

```powershell
python -m pytest -q
python -m evaluation.benchmark
python -m evaluation.independent_benchmark
```

Current development results:

- Automated tests: 162 passed
- Synthetic documents evaluated: 16
- Correct classification: 16/16
- Correct evaluated fields: 64/64
- Synthetic classification accuracy: 100%
- Synthetic evaluated field accuracy: 100%

The second synthetic dataset initially achieved
97.22% field accuracy before subsequent rule tuning.

The final results are development benchmark results,
not independent real-world accuracy measurements.

Further validation on authorized real-world FIR
documents is required before production deployment.

## 17. Team Responsibilities

### Member 1 — FIR Intelligence

- PDF and OCR processing
- Multilingual NLP
- Accident classification
- Structured field extraction
- Source evidence
- Confidence and missing-value handling
- Human verification functions
- Processing interface
- Testing and evaluation

### Member 2 — Backend and Geospatial

- FastAPI endpoint implementation
- Authentication and authorization
- PostgreSQL database persistence
- Verification history storage
- Geocoding
- PostGIS integration
- Accident hotspot detection

## 18. Integration Status

The FIR intelligence package is implemented,
tested and available for backend integration.

Live external AI validation and end-to-end backend
integration remain pending.
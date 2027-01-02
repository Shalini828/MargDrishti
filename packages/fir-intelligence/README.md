# MargDrishti FIR Intelligence

A multilingual Python package for extracting structured
road accident information from FIR PDF documents.

## Features

- Digital PDF extraction
- English and Hindi OCR
- Automatic OCR fallback
- Multilingual accident classification
- Structured extraction of 13 accident fields
- Contextual narrative extraction
- Field-level source evidence
- Confidence indicators
- Missing-value handling
- Optional Gemini-assisted extraction
- Human verification workflow
- Unified document processing interface

## Installation

From this package directory:

```powershell
python -m pip install -e ".[dev]"
```

## Requirements

- Python 3.11+
- PyMuPDF
- Pydantic
- Pillow
- RapidFuzz
- PyTesseract
- Tesseract OCR with eng and hin language data

## Quick Start

```python
from fir_intelligence import analyze_fir

result = analyze_fir(
    "path/to/synthetic_fir.pdf",
    language="eng+hin"
)

print(result.model_dump_json(indent=2))
```

## Public Processing Interfaces

| Function | Purpose |
|----------|---------|
| extract_pdf | Extract digital PDF text |
| process_fir | Process digital and scanned documents |
| classify_fir | Classify FIR content |
| extract_accident_record | Rule-based field extraction |
| hybrid_extract | Optional AI-assisted extraction |
| analyze_fir | Unified processing interface |
| review_field | Confirm or correct a field |
| approve_record | Approve a reviewed record |
| reject_record | Reject a record |
| get_unverified_fields | Identify pending field reviews |

## Supported Fields

- FIR number
- Police station
- Accident date
- Accident time
- Accident location
- Vehicle types
- Victim age
- Victim gender
- Severity
- Death count
- Injury count
- Legal sections
- Incident description

## Processing Limits

- PDF documents only
- Maximum file size: 20 MB
- Maximum document length: 100 pages

## Tests

```powershell
python -m pytest -q
```

## Evaluation

```powershell
python -m evaluation.benchmark
python -m evaluation.independent_benchmark
```

Current development results:

- 162 automated tests passed
- 16 synthetic documents evaluated
- 64/64 evaluated fields correct
- 100% synthetic classification accuracy

These are synthetic development results, not validated
real-world performance measurements.

## Limitations

- OCR quality depends on document readability.
- Confidence labels are heuristic indicators.
- Missing information is represented as null.
- Human verification remains necessary.
- Live Gemini connectivity is not yet validated.
- Database persistence is handled by the backend.

## Backend Integration

See the repository documentation:

../../docs/fir-integration.md
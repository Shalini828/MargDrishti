# MargDrishti

### AI-Powered Road Safety Intelligence Platform

MargDrishti transforms unstructured road accident reports
into actionable intelligence for proactive road safety
management.

## Problem Statement

Road accident information is often stored in unstructured
FIR documents, making systematic analysis, accident-prone
location identification and preventive planning difficult.

## Proposed Solution

MargDrishti combines artificial intelligence, multilingual
document processing, geospatial analytics and computer
vision to support data-driven road safety management.

## Core Modules

### 1. FIR Intelligence

- Digital and scanned PDF processing
- Hindi and English OCR
- Road accident classification
- Structured information extraction
- Contextual narrative understanding
- Field-level source evidence
- Confidence and missing-value handling
- Optional Gemini-assisted extraction
- Human verification and correction

### 2. Geospatial Intelligence

- Accident location geocoding
- Accident hotspot detection
- Spatial clustering
- PostgreSQL and PostGIS integration

### 3. Visual Analytics Dashboard

- Interactive accident maps
- Accident pattern visualization
- Severity and trend analysis
- FIR verification interface

### 4. AI Road Safety Audit

- Road infrastructure assessment
- Road defect identification
- Risk assessment
- Actionable safety report generation

## Technology Stack

| Component | Technology |
|-----------|------------|
| Programming Language | Python |
| PDF Processing | PyMuPDF |
| OCR | Tesseract |
| NLP | Multilingual rule-based extraction |
| AI Integration | Google Gemini adapter |
| Data Validation | Pydantic |
| Testing | Pytest |
| Planned Backend | FastAPI |
| Planned Database | PostgreSQL and PostGIS |

## Repository Structure

```text
MargDrishti/
├── backend/
├── frontend/
├── docs/
│   └── fir-integration.md
├── packages/
│   └── fir-intelligence/
│       ├── fir_intelligence/
│       ├── evaluation/
│       ├── samples/
│       ├── tests/
│       ├── pyproject.toml
│       └── README.md
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

Python 3.11 or higher is required.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e "./packages/fir-intelligence[dev]"
```

Install Tesseract OCR with English and Hindi language
data for scanned PDF processing.

## FIR Intelligence Usage

```python
from fir_intelligence import analyze_fir

result = analyze_fir(
    "path/to/synthetic_fir.pdf",
    language="eng+hin"
)

print(result.model_dump_json(indent=2))
```

## Testing

```powershell
cd packages/fir-intelligence
python -m pytest -q
```

## Development Evaluation

| Metric | Result |
|--------|--------|
| Automated tests | 162 passed |
| Synthetic documents | 16 |
| Correct classifications | 16/16 |
| Correct evaluated fields | 64/64 |
| Synthetic classification accuracy | 100% |
| Synthetic evaluated field accuracy | 100% |

These results represent synthetic development benchmarks,
including data used for subsequent rule tuning.
They do not establish real-world accuracy.

## Privacy and Responsible AI

- No fabricated missing information.
- No automated determination of legal responsibility.
- Human verification before record approval.
- Source evidence for extracted information.
- Sensitive FIR data must remain protected.
- External AI processing requires appropriate authorization.

## Integration Documentation

See [FIR Intelligence Integration Guide](docs/fir-integration.md).

## Development Status

The FIR intelligence module is implemented and tested.

Live Gemini validation, backend integration and
remaining platform modules are under development.

## Vision

Transform reactive accident reporting into proactive,
evidence-driven road safety management.
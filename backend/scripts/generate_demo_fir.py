from pathlib import Path
from tempfile import gettempdir

import pymupdf


output = Path(gettempdir()) / "margdrishti_demo_fir.pdf"

content = """
SYNTHETIC FIR - FOR DEMONSTRATION ONLY

FIR Number: 301/2026
Accident Date: 15/12/2026
Accident Location: Example Road
Vehicles Involved: Car and Bus
Number of Injured: 1

A road accident occurred at Example Road.

This is fictional data created for software testing.
"""

with pymupdf.open() as document:
    page = document.new_page()

    page.insert_text(
        (50, 50),
        content,
        fontsize=11,
    )

    document.save(str(output))

print(f"Demo FIR generated: {output}")
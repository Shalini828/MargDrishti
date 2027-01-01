from pydantic import BaseModel, Field


class ExtractedPage(BaseModel):
    page_number: int = Field(ge=1)
    text: str
    needs_ocr: bool = False
    extraction_method: str = "digital"

    ocr_confidence: float | None = Field(
        default=None,
        ge=0,
        le=100
    )


class ExtractedDocument(BaseModel):
    filename: str
    total_pages: int = Field(ge=1)

    pages: list[ExtractedPage] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )

    @property
    def full_text(self) -> str:
        return "\n\n".join(
            page.text for page in self.pages
        )

    @property
    def requires_ocr(self) -> bool:
        return any(
            page.needs_ocr for page in self.pages
        )

    @property
    def scanned_pages(self) -> list[int]:
        return [
            page.page_number
            for page in self.pages
            if page.needs_ocr
        ]

    @property
    def ocr_processed_pages(self) -> list[int]:
        return [
            page.page_number
            for page in self.pages
            if page.extraction_method == "ocr"
        ]

    @property
    def average_ocr_confidence(self) -> float | None:

        scores = [
            page.ocr_confidence
            for page in self.pages
            if page.ocr_confidence is not None
        ]

        if not scores:
            return None

        return round(
            sum(scores) / len(scores),
            2
        )
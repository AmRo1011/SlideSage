"""Lecture and Slide models for AI Quizzer.

Represents uploaded documents and their content structure.
"""

from datetime import datetime
from enum import Enum
from uuid import uuid4
from pydantic import BaseModel, Field


class FileType(str, Enum):
    """Supported file types for lecture materials."""
    PDF = "pdf"
    PPTX = "pptx"


class Slide(BaseModel):
    """Represents a single page (PDF) or slide (PPTX) within a lecture.
    
    For PDFs, each page is treated as a "slide".
    """
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique identifier")
    lecture_id: str = Field(..., description="Reference to parent Lecture")
    number: int = Field(..., ge=1, description="Page/slide number (1-indexed)")
    text_content: str = Field(default="", description="Extracted text content")
    
    @property
    def has_content(self) -> bool:
        """Check if slide has extractable text content."""
        return bool(self.text_content.strip())
    
    def get_excerpt(self, max_length: int = 500) -> str:
        """Get a truncated excerpt of the slide content."""
        content = self.text_content.strip()
        if len(content) <= max_length:
            return content
        return content[:max_length - 3] + "..."


class Lecture(BaseModel):
    """Represents an uploaded document containing lecture content.
    
    Contains metadata and references to extracted slides.
    """
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique identifier")
    filename: str = Field(..., min_length=1, description="Original file name")
    file_type: FileType = Field(..., description="File type (PDF or PPTX)")
    file_hash: str = Field(..., description="SHA-256 hash of file content")
    upload_timestamp: datetime = Field(
        default_factory=datetime.now, 
        description="When file was uploaded"
    )
    slides: list[Slide] = Field(default_factory=list, description="Extracted slides/pages")
    
    @property
    def total_pages(self) -> int:
        """Get total number of pages/slides."""
        return len(self.slides)
    
    @property
    def content_pages(self) -> list[Slide]:
        """Get only slides with text content."""
        return [s for s in self.slides if s.has_content]
    
    @property
    def total_content_pages(self) -> int:
        """Get count of slides with text content."""
        return len(self.content_pages)
    
    def get_slide(self, number: int) -> Slide | None:
        """Get a slide by its number (1-indexed)."""
        for slide in self.slides:
            if slide.number == number:
                return slide
        return None
    
    def get_all_text(self) -> str:
        """Get all text content concatenated."""
        return "\n\n".join(
            f"[Slide {s.number}]\n{s.text_content}" 
            for s in self.slides 
            if s.has_content
        )
    
    @classmethod
    def get_file_type_from_extension(cls, filename: str) -> FileType | None:
        """Determine file type from filename extension."""
        lower_name = filename.lower()
        if lower_name.endswith(".pdf"):
            return FileType.PDF
        elif lower_name.endswith(".pptx"):
            return FileType.PPTX
        return None
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "abc123",
                    "filename": "Cell Biology Lecture 3.pdf",
                    "file_type": "pdf",
                    "file_hash": "a1b2c3d4e5f6...",
                    "upload_timestamp": "2024-01-15T10:30:00",
                    "slides": [
                        {
                            "id": "slide1",
                            "lecture_id": "abc123",
                            "number": 1,
                            "text_content": "Cell Biology: Introduction to Organelles"
                        }
                    ]
                }
            ]
        }
    }

"""PDF content extractor for AI Quizzer.

Extracts text content from PDF files using PyMuPDF.
Each page is treated as a "slide" per Constitution requirements.
"""

import io
from typing import BinaryIO

import fitz  # PyMuPDF

from src.extractors.base import Extractor, ExtractionError
from src.models.lecture import Lecture, Slide, FileType


class PDFExtractor(Extractor):
    """Extracts text content from PDF documents.
    
    Uses PyMuPDF (fitz) for fast and reliable text extraction.
    Each PDF page is treated as a "slide" for consistent handling
    with PPTX files.
    """
    
    @property
    def supported_type(self) -> FileType:
        """Get the file type this extractor supports."""
        return FileType.PDF
    
    def extract(
        self, 
        file: BinaryIO, 
        filename: str,
        file_hash: str
    ) -> Lecture:
        """Extract content from a PDF document.
        
        Args:
            file: A binary file-like object containing the PDF
            filename: The original filename
            file_hash: Pre-computed hash of the file content
            
        Returns:
            A Lecture object containing all extracted pages as slides
            
        Raises:
            ExtractionError: If PDF extraction fails
        """
        try:
            # Read file content
            file.seek(0)
            pdf_bytes = file.read()
            
            # Open PDF with PyMuPDF
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            # Create the lecture
            lecture = Lecture(
                filename=filename,
                file_type=FileType.PDF,
                file_hash=file_hash,
                slides=[]
            )
            
            # Extract text from each page
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text("text")
                
                # Clean up the text
                text = self._clean_text(text)
                
                slide = Slide(
                    lecture_id=lecture.id,
                    number=page_num + 1,  # 1-indexed
                    text_content=text
                )
                lecture.slides.append(slide)
            
            doc.close()
            
            # Validate extraction
            if not lecture.slides:
                raise ExtractionError(f"No pages found in PDF: {filename}")
            
            if lecture.total_content_pages == 0:
                raise ExtractionError(
                    f"No extractable text found in PDF: {filename}. "
                    "The document may contain only images or scanned content."
                )
            
            return lecture
            
        except Exception as e:
            if isinstance(e, ExtractionError):
                raise
            raise ExtractionError(f"Failed to extract content from PDF: {filename}. Error: {str(e)}") from e
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text content.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text with normalized whitespace
        """
        if not text:
            return ""
        
        # Replace multiple newlines with double newline
        lines = text.split("\n")
        cleaned_lines = []
        
        for line in lines:
            # Strip whitespace from each line
            line = line.strip()
            if line:
                cleaned_lines.append(line)
        
        return "\n".join(cleaned_lines)

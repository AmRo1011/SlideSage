"""PPTX content extractor for AI Quizzer.

Extracts text content from PowerPoint files using python-pptx.
"""

import io
from typing import BinaryIO

from pptx import Presentation
from pptx.util import Inches

from src.extractors.base import Extractor, ExtractionError
from src.models.lecture import Lecture, Slide, FileType


class PPTXExtractor(Extractor):
    """Extracts text content from PowerPoint (PPTX) documents.
    
    Uses python-pptx for reliable extraction of text from
    shapes, text boxes, and placeholders.
    """
    
    @property
    def supported_type(self) -> FileType:
        """Get the file type this extractor supports."""
        return FileType.PPTX
    
    def extract(
        self, 
        file: BinaryIO, 
        filename: str,
        file_hash: str
    ) -> Lecture:
        """Extract content from a PowerPoint document.
        
        Args:
            file: A binary file-like object containing the PPTX
            filename: The original filename
            file_hash: Pre-computed hash of the file content
            
        Returns:
            A Lecture object containing all extracted slides
            
        Raises:
            ExtractionError: If PPTX extraction fails
        """
        try:
            # Read file content
            file.seek(0)
            
            # Open PPTX with python-pptx
            prs = Presentation(file)
            
            # Create the lecture
            lecture = Lecture(
                filename=filename,
                file_type=FileType.PPTX,
                file_hash=file_hash,
                slides=[]
            )
            
            # Extract text from each slide
            for slide_num, slide in enumerate(prs.slides, start=1):
                text = self._extract_slide_text(slide)
                
                # Clean up the text
                text = self._clean_text(text)
                
                slide_obj = Slide(
                    lecture_id=lecture.id,
                    number=slide_num,
                    text_content=text
                )
                lecture.slides.append(slide_obj)
            
            # Validate extraction
            if not lecture.slides:
                raise ExtractionError(f"No slides found in PPTX: {filename}")
            
            if lecture.total_content_pages == 0:
                raise ExtractionError(
                    f"No extractable text found in PPTX: {filename}. "
                    "The slides may contain only images."
                )
            
            return lecture
            
        except Exception as e:
            if isinstance(e, ExtractionError):
                raise
            raise ExtractionError(f"Failed to extract content from PPTX: {filename}. Error: {str(e)}") from e
    
    def _extract_slide_text(self, slide) -> str:
        """Extract all text from a slide.
        
        Args:
            slide: A python-pptx Slide object
            
        Returns:
            Combined text from all shapes on the slide
        """
        text_parts = []
        
        for shape in slide.shapes:
            # Check if shape has a text frame
            if hasattr(shape, "text_frame"):
                for paragraph in shape.text_frame.paragraphs:
                    para_text = ""
                    for run in paragraph.runs:
                        para_text += run.text
                    if para_text.strip():
                        text_parts.append(para_text.strip())
            
            # Check for tables
            if shape.has_table:
                table_text = self._extract_table_text(shape.table)
                if table_text:
                    text_parts.append(table_text)
        
        return "\n".join(text_parts)
    
    def _extract_table_text(self, table) -> str:
        """Extract text from a table.
        
        Args:
            table: A python-pptx Table object
            
        Returns:
            Combined text from all table cells
        """
        rows_text = []
        
        for row in table.rows:
            cells_text = []
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text:
                    cells_text.append(cell_text)
            if cells_text:
                rows_text.append(" | ".join(cells_text))
        
        return "\n".join(rows_text)
    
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

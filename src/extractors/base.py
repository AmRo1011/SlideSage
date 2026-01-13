"""Base extractor interface for AI Quizzer.

Defines the abstract interface for document content extractors.
"""

from abc import ABC, abstractmethod
from typing import BinaryIO

from src.models.lecture import Lecture, FileType


class Extractor(ABC):
    """Abstract base class for document content extractors.
    
    All extractors must implement the extract method to convert
    document content into a Lecture object with Slides.
    """
    
    @property
    @abstractmethod
    def supported_type(self) -> FileType:
        """Get the file type this extractor supports."""
        pass
    
    @abstractmethod
    def extract(
        self, 
        file: BinaryIO, 
        filename: str,
        file_hash: str
    ) -> Lecture:
        """Extract content from a document.
        
        Args:
            file: A binary file-like object containing the document
            filename: The original filename
            file_hash: Pre-computed hash of the file content
            
        Returns:
            A Lecture object containing all extracted slides
            
        Raises:
            ExtractionError: If extraction fails
        """
        pass
    
    def can_extract(self, filename: str) -> bool:
        """Check if this extractor can handle the given file.
        
        Args:
            filename: The filename to check
            
        Returns:
            True if this extractor can handle the file type
        """
        file_type = Lecture.get_file_type_from_extension(filename)
        return file_type == self.supported_type


class ExtractionError(Exception):
    """Raised when document extraction fails."""
    pass


def get_extractor(filename: str) -> Extractor:
    """Get the appropriate extractor for a file.
    
    Args:
        filename: The filename to get an extractor for
        
    Returns:
        An Extractor instance for the file type
        
    Raises:
        ValueError: If no extractor supports the file type
    """
    from src.extractors.pdf_extractor import PDFExtractor
    from src.extractors.pptx_extractor import PPTXExtractor
    
    extractors: list[Extractor] = [
        PDFExtractor(),
        PPTXExtractor(),
    ]
    
    for extractor in extractors:
        if extractor.can_extract(filename):
            return extractor
    
    raise ValueError(f"No extractor available for file: {filename}")

# Extractors Package
"""Document content extractors for AI Quizzer."""

from src.extractors.base import Extractor
from src.extractors.pdf_extractor import PDFExtractor
from src.extractors.pptx_extractor import PPTXExtractor

__all__ = [
    "Extractor",
    "PDFExtractor",
    "PPTXExtractor",
]

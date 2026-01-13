"""Tests for PDF extractor."""

import pytest
import io
from unittest.mock import Mock, patch, MagicMock

from src.extractors.pdf_extractor import PDFExtractor
from src.extractors.base import ExtractionError
from src.models.lecture import FileType


class TestPDFExtractor:
    """Tests for PDFExtractor class."""
    
    def test_supported_type(self):
        """Test that PDF extractor supports PDF type."""
        extractor = PDFExtractor()
        assert extractor.supported_type == FileType.PDF
    
    def test_can_extract_pdf(self):
        """Test can_extract returns True for PDF files."""
        extractor = PDFExtractor()
        assert extractor.can_extract("document.pdf") is True
        assert extractor.can_extract("DOCUMENT.PDF") is True
    
    def test_cannot_extract_non_pdf(self):
        """Test can_extract returns False for non-PDF files."""
        extractor = PDFExtractor()
        assert extractor.can_extract("document.pptx") is False
        assert extractor.can_extract("document.doc") is False
        assert extractor.can_extract("document.txt") is False
    
    @patch('src.extractors.pdf_extractor.fitz.open')
    def test_extract_valid_pdf(self, mock_fitz_open):
        """Test extraction from a valid PDF."""
        # Setup mock
        mock_doc = MagicMock()
        mock_page = MagicMock()
        mock_page.get_text.return_value = "This is test content"
        mock_doc.__len__ = Mock(return_value=2)
        mock_doc.__iter__ = Mock(return_value=iter([mock_page, mock_page]))
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_fitz_open.return_value = mock_doc
        
        extractor = PDFExtractor()
        
        file_content = b"fake pdf content"
        file = io.BytesIO(file_content)
        
        lecture = extractor.extract(
            file=file,
            filename="test.pdf",
            file_hash="abc123"
        )
        
        assert lecture.filename == "test.pdf"
        assert lecture.file_type == FileType.PDF
        assert lecture.file_hash == "abc123"
        assert lecture.total_pages == 2
        assert all(s.text_content == "This is test content" for s in lecture.slides)
    
    @patch('src.extractors.pdf_extractor.fitz.open')
    def test_extract_empty_pdf_raises_error(self, mock_fitz_open):
        """Test that extracting from empty PDF raises error."""
        mock_doc = MagicMock()
        mock_doc.__len__ = Mock(return_value=0)
        mock_fitz_open.return_value = mock_doc
        
        extractor = PDFExtractor()
        
        file = io.BytesIO(b"fake content")
        
        with pytest.raises(ExtractionError) as exc_info:
            extractor.extract(file=file, filename="empty.pdf", file_hash="abc")
        
        assert "No pages found" in str(exc_info.value)
    
    @patch('src.extractors.pdf_extractor.fitz.open')
    def test_extract_no_text_raises_error(self, mock_fitz_open):
        """Test that PDF with no text content raises error."""
        mock_doc = MagicMock()
        mock_page = MagicMock()
        mock_page.get_text.return_value = ""  # No text
        mock_doc.__len__ = Mock(return_value=1)
        mock_doc.__getitem__ = Mock(return_value=mock_page)
        mock_fitz_open.return_value = mock_doc
        
        extractor = PDFExtractor()
        
        file = io.BytesIO(b"fake content")
        
        with pytest.raises(ExtractionError) as exc_info:
            extractor.extract(file=file, filename="image_only.pdf", file_hash="abc")
        
        assert "No extractable text" in str(exc_info.value)
    
    def test_clean_text(self):
        """Test text cleaning method."""
        extractor = PDFExtractor()
        
        # Test with extra whitespace
        text = "  Hello  \n\n  World  \n\n\n  "
        cleaned = extractor._clean_text(text)
        
        assert "  " not in cleaned  # No double spaces within lines
        assert cleaned.startswith("Hello")
        
    def test_clean_text_empty(self):
        """Test cleaning empty text."""
        extractor = PDFExtractor()
        
        assert extractor._clean_text("") == ""
        assert extractor._clean_text("   ") == ""

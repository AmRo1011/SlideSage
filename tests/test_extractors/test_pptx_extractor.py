"""Tests for PPTX extractor."""

import pytest
import io
from unittest.mock import Mock, patch, MagicMock

from src.extractors.pptx_extractor import PPTXExtractor
from src.extractors.base import ExtractionError
from src.models.lecture import FileType


class TestPPTXExtractor:
    """Tests for PPTXExtractor class."""
    
    def test_supported_type(self):
        """Test that PPTX extractor supports PPTX type."""
        extractor = PPTXExtractor()
        assert extractor.supported_type == FileType.PPTX
    
    def test_can_extract_pptx(self):
        """Test can_extract returns True for PPTX files."""
        extractor = PPTXExtractor()
        assert extractor.can_extract("presentation.pptx") is True
        assert extractor.can_extract("PRESENTATION.PPTX") is True
    
    def test_cannot_extract_non_pptx(self):
        """Test can_extract returns False for non-PPTX files."""
        extractor = PPTXExtractor()
        assert extractor.can_extract("document.pdf") is False
        assert extractor.can_extract("document.ppt") is False  # Old format
        assert extractor.can_extract("document.doc") is False
    
    @patch('src.extractors.pptx_extractor.Presentation')
    def test_extract_valid_pptx(self, mock_presentation_class):
        """Test extraction from a valid PPTX."""
        # Setup mock presentation
        mock_prs = MagicMock()
        
        # Create mock slides with shapes
        mock_shape = MagicMock()
        mock_shape.has_table = False
        mock_text_frame = MagicMock()
        mock_paragraph = MagicMock()
        mock_run = MagicMock()
        mock_run.text = "Test slide content"
        mock_paragraph.runs = [mock_run]
        mock_text_frame.paragraphs = [mock_paragraph]
        mock_shape.text_frame = mock_text_frame
        
        mock_slide = MagicMock()
        mock_slide.shapes = [mock_shape]
        
        mock_prs.slides = [mock_slide, mock_slide]  # 2 slides
        mock_presentation_class.return_value = mock_prs
        
        extractor = PPTXExtractor()
        
        file = io.BytesIO(b"fake pptx content")
        
        lecture = extractor.extract(
            file=file,
            filename="test.pptx",
            file_hash="xyz789"
        )
        
        assert lecture.filename == "test.pptx"
        assert lecture.file_type == FileType.PPTX
        assert lecture.file_hash == "xyz789"
        assert lecture.total_pages == 2
    
    @patch('src.extractors.pptx_extractor.Presentation')
    def test_extract_empty_pptx_raises_error(self, mock_presentation_class):
        """Test that extracting from empty PPTX raises error."""
        mock_prs = MagicMock()
        mock_prs.slides = []
        mock_presentation_class.return_value = mock_prs
        
        extractor = PPTXExtractor()
        
        file = io.BytesIO(b"fake content")
        
        with pytest.raises(ExtractionError) as exc_info:
            extractor.extract(file=file, filename="empty.pptx", file_hash="abc")
        
        assert "No slides found" in str(exc_info.value)
    
    @patch('src.extractors.pptx_extractor.Presentation')
    def test_extract_no_text_raises_error(self, mock_presentation_class):
        """Test that PPTX with no text content raises error."""
        mock_prs = MagicMock()
        mock_slide = MagicMock()
        mock_slide.shapes = []  # No shapes with text
        mock_prs.slides = [mock_slide]
        mock_presentation_class.return_value = mock_prs
        
        extractor = PPTXExtractor()
        
        file = io.BytesIO(b"fake content")
        
        with pytest.raises(ExtractionError) as exc_info:
            extractor.extract(file=file, filename="image_only.pptx", file_hash="abc")
        
        assert "No extractable text" in str(exc_info.value)
    
    def test_clean_text(self):
        """Test text cleaning method."""
        extractor = PPTXExtractor()
        
        text = "  Title  \n\n  Bullet 1  \n  Bullet 2  "
        cleaned = extractor._clean_text(text)
        
        assert cleaned.startswith("Title")
        assert "Bullet 1" in cleaned
        assert "Bullet 2" in cleaned
    
    def test_clean_text_empty(self):
        """Test cleaning empty text."""
        extractor = PPTXExtractor()
        
        assert extractor._clean_text("") == ""
        assert extractor._clean_text("   ") == ""
    
    def test_extract_table_text(self):
        """Test table text extraction."""
        extractor = PPTXExtractor()
        
        # Create mock table
        mock_table = MagicMock()
        mock_row1 = MagicMock()
        mock_cell1 = MagicMock()
        mock_cell1.text = "Header 1"
        mock_cell2 = MagicMock()
        mock_cell2.text = "Header 2"
        mock_row1.cells = [mock_cell1, mock_cell2]
        
        mock_row2 = MagicMock()
        mock_cell3 = MagicMock()
        mock_cell3.text = "Value 1"
        mock_cell4 = MagicMock()
        mock_cell4.text = "Value 2"
        mock_row2.cells = [mock_cell3, mock_cell4]
        
        mock_table.rows = [mock_row1, mock_row2]
        
        table_text = extractor._extract_table_text(mock_table)
        
        assert "Header 1" in table_text
        assert "Header 2" in table_text
        assert "Value 1" in table_text
        assert "Value 2" in table_text
        assert "|" in table_text  # Table separator

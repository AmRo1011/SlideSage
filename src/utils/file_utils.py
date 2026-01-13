"""File utility functions for AI Quizzer.

Provides file validation and handling utilities.
"""

from pathlib import Path
from typing import BinaryIO

from src.config import config


# Supported file extensions
SUPPORTED_EXTENSIONS = {".pdf", ".pptx"}


def get_file_extension(filename: str) -> str:
    """Get the lowercase extension of a file.
    
    Args:
        filename: The filename or path
        
    Returns:
        The lowercase extension including the dot (e.g., ".pdf")
    """
    return Path(filename).suffix.lower()


def validate_file_extension(filename: str) -> tuple[bool, str]:
    """Validate that a file has a supported extension.
    
    Args:
        filename: The filename to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    ext = get_file_extension(filename)
    
    if not ext:
        return False, "File has no extension. Please upload a PDF or PPTX file."
    
    if ext not in SUPPORTED_EXTENSIONS:
        return False, f"Unsupported file type '{ext}'. Only PDF and PPTX files are supported."
    
    return True, ""


def validate_file_size(file_size: int, filename: str = "file") -> tuple[bool, str]:
    """Validate that a file is within the size limit.
    
    Args:
        file_size: Size of the file in bytes
        filename: Name of the file (for error message)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    max_size = config.get_max_file_size_bytes()
    
    if file_size > max_size:
        size_mb = file_size / (1024 * 1024)
        return False, f"File '{filename}' is too large ({size_mb:.1f}MB). Maximum size is {config.MAX_FILE_SIZE_MB}MB."
    
    return True, ""


def validate_uploaded_file(filename: str, file_size: int) -> tuple[bool, str]:
    """Validate an uploaded file for extension and size.
    
    Args:
        filename: The filename to validate
        file_size: Size of the file in bytes
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check extension first
    is_valid, error = validate_file_extension(filename)
    if not is_valid:
        return is_valid, error
    
    # Then check size
    is_valid, error = validate_file_size(file_size, filename)
    if not is_valid:
        return is_valid, error
    
    return True, ""


def read_file_bytes(file: BinaryIO) -> bytes:
    """Read all bytes from a file-like object.
    
    Args:
        file: A binary file-like object
        
    Returns:
        The file content as bytes
    """
    # Ensure we're at the start
    file.seek(0)
    content = file.read()
    # Reset position for potential re-reads
    file.seek(0)
    return content

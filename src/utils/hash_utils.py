"""Hash utility functions for AI Quizzer.

Provides file hashing for cache invalidation.
Follows Constitution Principle IV: Caching Strategy.
"""

import hashlib
from pathlib import Path
from typing import BinaryIO


def compute_content_hash(content: bytes) -> str:
    """Compute SHA-256 hash of byte content.
    
    Args:
        content: The bytes to hash
        
    Returns:
        The hexadecimal hash string
    """
    return hashlib.sha256(content).hexdigest()


def compute_file_hash(file: BinaryIO | Path | str) -> str:
    """Compute SHA-256 hash of a file.
    
    Args:
        file: A file-like object, Path, or path string
        
    Returns:
        The hexadecimal hash string
    """
    if isinstance(file, (str, Path)):
        # It's a path - read the file
        with open(file, "rb") as f:
            return compute_content_hash(f.read())
    else:
        # It's a file-like object
        # Save current position
        current_pos = file.tell()
        file.seek(0)
        
        # Read and hash
        content = file.read()
        hash_value = compute_content_hash(content)
        
        # Restore position
        file.seek(current_pos)
        
        return hash_value


def compute_cache_key(file_hash: str, difficulty: str, num_questions: int) -> str:
    """Compute a cache key for a specific quiz configuration.
    
    Args:
        file_hash: The hash of the source file(s)
        difficulty: The difficulty setting
        num_questions: Number of questions requested
        
    Returns:
        A unique cache key string
    """
    key_parts = f"{file_hash}:{difficulty}:{num_questions}"
    return hashlib.sha256(key_parts.encode()).hexdigest()[:16]


def compute_multi_file_hash(file_hashes: list[str]) -> str:
    """Compute a combined hash for multiple files.
    
    Args:
        file_hashes: List of individual file hashes
        
    Returns:
        A combined hash representing all files
    """
    # Sort to ensure consistent ordering
    sorted_hashes = sorted(file_hashes)
    combined = ":".join(sorted_hashes)
    return compute_content_hash(combined.encode())

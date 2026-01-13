"""Configuration module for AI Quizzer.

Loads environment variables from .env file and provides typed configuration access.
Follows Constitution Principle I: Security First - API keys from environment only.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""
    
    # Required
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    
    # Optional with defaults
    LLM_API_BASE: str = os.getenv("LLM_API_BASE", "https://api.openai.com/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    CACHE_DIR: Path = Path(os.getenv("CACHE_DIR", ".cache"))
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "50"))
    
    # Custom API key (set at runtime from UI)
    _custom_api_key: str = ""
    
    @classmethod
    def set_custom_api_key(cls, key: str) -> None:
        """Set a custom API key from user input.
        
        Args:
            key: The custom API key
        """
        cls._custom_api_key = key
    
    @classmethod
    def get_active_api_key(cls) -> str:
        """Get the active API key (custom or default).
        
        Returns:
            The API key to use
        """
        if cls._custom_api_key and cls._custom_api_key.strip():
            return cls._custom_api_key.strip()
        return cls.LLM_API_KEY
    
    @classmethod
    def validate(cls, use_custom: bool = False) -> tuple[bool, str]:
        """Validate required configuration.
        
        Args:
            use_custom: If True, validate the custom API key
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        key = cls.get_active_api_key() if use_custom else cls.LLM_API_KEY
        
        if not key:
            return False, "LLM_API_KEY is not set. Please configure your .env file or enter your own API key."
        
        if key == "your-api-key-here":
            return False, "LLM_API_KEY has not been configured. Please add your actual API key."
        
        return True, ""
    
    @classmethod
    def get_max_file_size_bytes(cls) -> int:
        """Get maximum file size in bytes."""
        return cls.MAX_FILE_SIZE_MB * 1024 * 1024
    
    @classmethod
    def ensure_cache_dir(cls) -> Path:
        """Ensure cache directory exists and return its path."""
        cls.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        return cls.CACHE_DIR


# Singleton instance for easy access
config = Config()


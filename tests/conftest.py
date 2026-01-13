"""Pytest configuration and fixtures for AI Quizzer tests."""

import pytest
from unittest.mock import Mock, patch
from pathlib import Path
import tempfile
import os

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def sample_pdf_content():
    """Sample PDF text content for testing."""
    return """
    [Slide 1]
    Introduction to Machine Learning
    Machine learning is a subset of artificial intelligence that enables
    systems to learn and improve from experience without being explicitly programmed.
    
    [Slide 2]
    Types of Machine Learning
    - Supervised Learning: Uses labeled data
    - Unsupervised Learning: Finds patterns in unlabeled data
    - Reinforcement Learning: Learns through rewards and punishments
    
    [Slide 3]
    Applications of Machine Learning
    Machine learning is used in:
    - Image recognition
    - Natural language processing
    - Recommendation systems
    - Fraud detection
    """


@pytest.fixture
def sample_question_data():
    """Sample valid question data for testing."""
    return {
        "question": "What is machine learning a subset of?",
        "options": {
            "A": "Database Management",
            "B": "Artificial Intelligence",
            "C": "Web Development",
            "D": "Network Security"
        },
        "correct_answer": "B",
        "difficulty": "easy",
        "evidence": {
            "lecture_name": "ML_Introduction.pdf",
            "slide_number": 1,
            "excerpt": "Machine learning is a subset of artificial intelligence"
        }
    }


@pytest.fixture
def sample_questions_list():
    """List of sample questions for testing."""
    return [
        {
            "question": "What is machine learning a subset of?",
            "options": {
                "A": "Database Management",
                "B": "Artificial Intelligence",
                "C": "Web Development",
                "D": "Network Security"
            },
            "correct_answer": "B",
            "difficulty": "easy",
            "evidence": {
                "lecture_name": "ML_Introduction.pdf",
                "slide_number": 1,
                "excerpt": "Machine learning is a subset of artificial intelligence"
            }
        },
        {
            "question": "Which type of machine learning uses labeled data?",
            "options": {
                "A": "Unsupervised Learning",
                "B": "Reinforcement Learning",
                "C": "Supervised Learning",
                "D": "Deep Learning"
            },
            "correct_answer": "C",
            "difficulty": "medium",
            "evidence": {
                "lecture_name": "ML_Introduction.pdf",
                "slide_number": 2,
                "excerpt": "Supervised Learning: Uses labeled data"
            }
        }
    ]


@pytest.fixture
def mock_llm_client():
    """Mock LLM client for testing."""
    mock = Mock()
    mock.generate.return_value = "This is a test response."
    mock.generate_json.return_value = []
    return mock


@pytest.fixture
def temp_cache_dir():
    """Temporary cache directory for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_env_vars():
    """Mock environment variables for testing."""
    with patch.dict(os.environ, {
        "LLM_API_KEY": "test-api-key",
        "LLM_API_BASE": "https://api.test.com/v1",
        "LLM_MODEL": "test-model",
        "CACHE_DIR": ".test_cache",
        "MAX_FILE_SIZE_MB": "10"
    }):
        yield


@pytest.fixture
def sample_lecture():
    """Sample Lecture object for testing."""
    from src.models.lecture import Lecture, Slide, FileType
    
    lecture = Lecture(
        filename="test_lecture.pdf",
        file_type=FileType.PDF,
        file_hash="abc123",
        slides=[
            Slide(
                lecture_id="test",
                number=1,
                text_content="Introduction to Machine Learning"
            ),
            Slide(
                lecture_id="test",
                number=2,
                text_content="Types of Machine Learning: Supervised, Unsupervised"
            )
        ]
    )
    return lecture

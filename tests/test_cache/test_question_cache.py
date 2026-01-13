"""Tests for question cache."""

import pytest
import json
from pathlib import Path
import tempfile

from src.cache.question_cache import QuestionCache
from src.models.question import Question, DifficultyLevel


class TestQuestionCache:
    """Tests for QuestionCache class."""
    
    @pytest.fixture
    def temp_cache_dir(self):
        """Create a temporary cache directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def sample_questions(self):
        """Create sample questions for caching."""
        return [
            Question(
                question="What is AI a subset of?",
                options={
                    "A": "Machine Learning",
                    "B": "Computer Science",
                    "C": "Data Science",
                    "D": "Statistics"
                },
                correct_answer="B",
                difficulty=DifficultyLevel.EASY,
                evidence={
                    "lecture_name": "test.pdf",
                    "slide_number": 1,
                    "excerpt": "AI is part of computer science."
                }
            ),
            Question(
                question="What type of learning uses labeled data?",
                options={
                    "A": "Unsupervised",
                    "B": "Reinforcement",
                    "C": "Supervised",
                    "D": "Semi-supervised"
                },
                correct_answer="C",
                difficulty=DifficultyLevel.MEDIUM,
                evidence={
                    "lecture_name": "test.pdf",
                    "slide_number": 2,
                    "excerpt": "Supervised learning uses labeled data."
                }
            )
        ]
    
    def test_cache_set_and_get(self, temp_cache_dir, sample_questions):
        """Test setting and getting cached questions."""
        cache = QuestionCache(cache_dir=temp_cache_dir)
        
        # Set cache
        cache.set(
            file_hash="abc123",
            difficulty="mixed",
            num_questions=2,
            questions=sample_questions
        )
        
        # Get cache
        result = cache.get(
            file_hash="abc123",
            difficulty="mixed",
            num_questions=2
        )
        
        assert result is not None
        assert len(result) == 2
        assert result[0].question == sample_questions[0].question
        assert result[1].correct_answer == "C"
    
    def test_cache_miss_returns_none(self, temp_cache_dir):
        """Test that cache miss returns None."""
        cache = QuestionCache(cache_dir=temp_cache_dir)
        
        result = cache.get(
            file_hash="nonexistent",
            difficulty="easy",
            num_questions=5
        )
        
        assert result is None
    
    def test_different_params_different_cache(self, temp_cache_dir, sample_questions):
        """Test that different parameters use different cache entries."""
        cache = QuestionCache(cache_dir=temp_cache_dir)
        
        # Set cache with one config
        cache.set(
            file_hash="abc123",
            difficulty="easy",
            num_questions=5,
            questions=sample_questions
        )
        
        # Try to get with different config
        result = cache.get(
            file_hash="abc123",
            difficulty="hard",  # Different difficulty
            num_questions=5
        )
        
        assert result is None  # Should not find it
    
    def test_cache_clear(self, temp_cache_dir, sample_questions):
        """Test clearing the cache."""
        cache = QuestionCache(cache_dir=temp_cache_dir)
        
        # Add some cache entries
        cache.set("hash1", "easy", 5, sample_questions)
        cache.set("hash2", "medium", 10, sample_questions)
        
        # Verify they exist
        assert cache.get("hash1", "easy", 5) is not None
        assert cache.get("hash2", "medium", 10) is not None
        
        # Clear cache
        count = cache.clear()
        
        assert count == 2
        
        # Verify they're gone
        assert cache.get("hash1", "easy", 5) is None
        assert cache.get("hash2", "medium", 10) is None
    
    def test_cache_stats(self, temp_cache_dir, sample_questions):
        """Test getting cache statistics."""
        cache = QuestionCache(cache_dir=temp_cache_dir)
        
        # Initially empty
        stats = cache.get_cache_stats()
        assert stats["entries"] == 0
        
        # Add entries
        cache.set("hash1", "easy", 5, sample_questions)
        cache.set("hash2", "medium", 10, sample_questions)
        
        stats = cache.get_cache_stats()
        assert stats["entries"] == 2
        assert stats["total_size_bytes"] > 0
    
    def test_cache_handles_corrupted_file(self, temp_cache_dir):
        """Test that corrupted cache files are handled gracefully."""
        cache = QuestionCache(cache_dir=temp_cache_dir)
        
        # Create a corrupted cache file
        cache_path = temp_cache_dir / "corrupted.json"
        cache_path.write_text("not valid json {{{")
        
        # Cache should handle this and return None
        # (Note: this tests the internal error handling)
        result = cache.get("corrupted", "easy", 5)
        
        # Should return None (cache miss), not raise an error
        assert result is None
    
    def test_cache_creates_directory(self):
        """Test that cache creates its directory if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_dir = Path(tmpdir) / "nested" / "cache" / "dir"
            
            # Directory doesn't exist yet
            assert not cache_dir.exists()
            
            # Create cache with nested directory
            cache = QuestionCache(cache_dir=cache_dir)
            
            # Directory should now exist
            assert cache_dir.exists()
    
    def test_cache_file_content_is_valid_json(self, temp_cache_dir, sample_questions):
        """Test that cache files contain valid JSON."""
        cache = QuestionCache(cache_dir=temp_cache_dir)
        
        cache.set("test123", "easy", 2, sample_questions)
        
        # Find the cache file
        cache_files = list(temp_cache_dir.glob("*.json"))
        assert len(cache_files) == 1
        
        # Read and parse the file
        with open(cache_files[0]) as f:
            data = json.load(f)
        
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["question"] == sample_questions[0].question

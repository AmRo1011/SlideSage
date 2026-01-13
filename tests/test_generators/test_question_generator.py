"""Tests for question generator."""

import pytest
from unittest.mock import Mock, patch, MagicMock

from src.generators.question_generator import QuestionGenerator, QuestionGenerationError
from src.generators.llm_client import LLMError
from src.models.lecture import Lecture, Slide, FileType
from src.models.question import Question, DifficultyLevel


class TestQuestionGenerator:
    """Tests for QuestionGenerator class."""
    
    @pytest.fixture
    def mock_llm_client(self):
        """Create a mock LLM client."""
        mock = Mock()
        return mock
    
    @pytest.fixture
    def sample_lecture(self):
        """Create a sample lecture for testing."""
        return Lecture(
            filename="test_lecture.pdf",
            file_type=FileType.PDF,
            file_hash="abc123",
            slides=[
                Slide(
                    lecture_id="test",
                    number=1,
                    text_content="Machine learning is a subset of AI."
                ),
                Slide(
                    lecture_id="test",
                    number=2,
                    text_content="Supervised learning uses labeled data."
                )
            ]
        )
    
    @pytest.fixture
    def valid_questions_response(self):
        """Valid LLM response with questions."""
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
                    "lecture_name": "test_lecture.pdf",
                    "slide_number": 1,
                    "excerpt": "Machine learning is a subset of AI."
                }
            }
        ]
    
    def test_generate_with_no_lectures_raises_error(self, mock_llm_client):
        """Test that generating with no lectures raises error."""
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        with pytest.raises(QuestionGenerationError) as exc_info:
            generator.generate(lectures=[], num_questions=5)
        
        assert "No lectures provided" in str(exc_info.value)
    
    def test_generate_with_zero_questions_raises_error(self, mock_llm_client, sample_lecture):
        """Test that generating zero questions raises error."""
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        with pytest.raises(QuestionGenerationError) as exc_info:
            generator.generate(lectures=[sample_lecture], num_questions=0)
        
        assert "at least 1" in str(exc_info.value)
    
    def test_generate_with_invalid_difficulty_raises_error(self, mock_llm_client, sample_lecture):
        """Test that invalid difficulty raises error."""
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        with pytest.raises(QuestionGenerationError) as exc_info:
            generator.generate(
                lectures=[sample_lecture],
                num_questions=5,
                difficulty="invalid"
            )
        
        assert "Invalid difficulty" in str(exc_info.value)
    
    def test_generate_success(self, mock_llm_client, sample_lecture, valid_questions_response):
        """Test successful question generation."""
        mock_llm_client.generate_json.return_value = valid_questions_response
        
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        questions = generator.generate(
            lectures=[sample_lecture],
            num_questions=1,
            difficulty="mixed"
        )
        
        assert len(questions) == 1
        assert isinstance(questions[0], Question)
        assert questions[0].correct_answer == "B"
        assert questions[0].difficulty == DifficultyLevel.EASY
    
    def test_generate_filters_invalid_questions(self, mock_llm_client, sample_lecture):
        """Test that invalid questions are filtered out."""
        # Response with one valid and one invalid question
        response = [
            {
                "question": "Valid question here?",
                "options": {
                    "A": "Option 1",
                    "B": "Option 2",
                    "C": "Option 3",
                    "D": "Option 4"
                },
                "correct_answer": "A",
                "difficulty": "easy",
                "evidence": {
                    "lecture_name": "test.pdf",
                    "slide_number": 1,
                    "excerpt": "Some text"
                }
            },
            {
                # Invalid: missing required fields
                "question": "Incomplete question"
            }
        ]
        mock_llm_client.generate_json.return_value = response
        
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        questions = generator.generate(
            lectures=[sample_lecture],
            num_questions=2,
            difficulty="easy"
        )
        
        assert len(questions) == 1  # Only valid question returned
    
    def test_generate_handles_llm_error(self, mock_llm_client, sample_lecture):
        """Test that LLM errors are handled properly."""
        mock_llm_client.generate_json.side_effect = LLMError("API Error")
        
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        with pytest.raises(QuestionGenerationError) as exc_info:
            generator.generate(lectures=[sample_lecture], num_questions=5)
        
        assert "LLM generation failed" in str(exc_info.value)
    
    def test_generate_filters_duplicate_options(self, mock_llm_client, sample_lecture):
        """Test that questions with duplicate options are filtered."""
        response = [
            {
                "question": "Question with duplicates?",
                "options": {
                    "A": "Same Option",
                    "B": "Same Option",  # Duplicate!
                    "C": "Different",
                    "D": "Another"
                },
                "correct_answer": "A",
                "difficulty": "easy",
                "evidence": {
                    "lecture_name": "test.pdf",
                    "slide_number": 1,
                    "excerpt": "Some text"
                }
            }
        ]
        mock_llm_client.generate_json.return_value = response
        
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        with pytest.raises(QuestionGenerationError) as exc_info:
            generator.generate(lectures=[sample_lecture], num_questions=1)
        
        # Should raise because no valid questions remain
        assert "No valid questions" in str(exc_info.value)
    
    def test_generate_explanation(self, mock_llm_client):
        """Test explanation generation."""
        mock_llm_client.generate.return_value = "This is the explanation."
        
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        question = Question(
            question="Test question?",
            options={
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            },
            correct_answer="B",
            difficulty=DifficultyLevel.EASY,
            evidence={
                "lecture_name": "test.pdf",
                "slide_number": 1,
                "excerpt": "Test excerpt"
            }
        )
        
        explanation = generator.generate_explanation(question)
        
        assert explanation == "This is the explanation."
        mock_llm_client.generate.assert_called_once()
    
    def test_combine_lecture_content(self, mock_llm_client, sample_lecture):
        """Test combining content from multiple lectures."""
        generator = QuestionGenerator(llm_client=mock_llm_client)
        
        combined = generator._combine_lecture_content([sample_lecture])
        
        assert "test_lecture.pdf" in combined
        assert "Machine learning is a subset of AI" in combined
        assert "Supervised learning uses labeled data" in combined

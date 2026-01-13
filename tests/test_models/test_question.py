"""Tests for Question model."""

import pytest
from pydantic import ValidationError

from src.models.question import (
    Question,
    Options,
    Evidence,
    DifficultyLevel,
    AnswerChoice
)


class TestOptions:
    """Tests for Options model."""
    
    def test_valid_options(self):
        """Test creating valid options."""
        options = Options(
            A="First option",
            B="Second option",
            C="Third option",
            D="Fourth option"
        )
        
        assert options.A == "First option"
        assert options.B == "Second option"
        assert options.C == "Third option"
        assert options.D == "Fourth option"
    
    def test_options_strip_whitespace(self):
        """Test that options strip whitespace."""
        options = Options(
            A="  First  ",
            B="  Second  ",
            C="  Third  ",
            D="  Fourth  "
        )
        
        assert options.A == "First"
        assert options.B == "Second"
    
    def test_options_reject_empty(self):
        """Test that empty options are rejected."""
        with pytest.raises(ValidationError):
            Options(A="", B="Second", C="Third", D="Fourth")
    
    def test_are_distinct_true(self):
        """Test are_distinct returns True for distinct options."""
        options = Options(A="A", B="B", C="C", D="D")
        assert options.are_distinct() is True
    
    def test_are_distinct_false(self):
        """Test are_distinct returns False for duplicate options."""
        options = Options(A="Same", B="Same", C="C", D="D")
        assert options.are_distinct() is False
    
    def test_to_list(self):
        """Test converting options to list."""
        options = Options(A="One", B="Two", C="Three", D="Four")
        result = options.to_list()
        
        assert result == [
            ("A", "One"),
            ("B", "Two"),
            ("C", "Three"),
            ("D", "Four")
        ]


class TestEvidence:
    """Tests for Evidence model."""
    
    def test_valid_evidence(self):
        """Test creating valid evidence."""
        evidence = Evidence(
            lecture_name="Test Lecture.pdf",
            slide_number=5,
            excerpt="This is the relevant text."
        )
        
        assert evidence.lecture_name == "Test Lecture.pdf"
        assert evidence.slide_number == 5
        assert evidence.excerpt == "This is the relevant text."
    
    def test_evidence_truncates_long_excerpt(self):
        """Test that long excerpts are truncated."""
        long_text = "x" * 600
        evidence = Evidence(
            lecture_name="Test.pdf",
            slide_number=1,
            excerpt=long_text
        )
        
        assert len(evidence.excerpt) == 500
        assert evidence.excerpt.endswith("...")
    
    def test_evidence_rejects_zero_slide(self):
        """Test that slide_number must be at least 1."""
        with pytest.raises(ValidationError):
            Evidence(
                lecture_name="Test.pdf",
                slide_number=0,
                excerpt="Text"
            )
    
    def test_evidence_rejects_negative_slide(self):
        """Test that slide_number cannot be negative."""
        with pytest.raises(ValidationError):
            Evidence(
                lecture_name="Test.pdf",
                slide_number=-1,
                excerpt="Text"
            )


class TestQuestion:
    """Tests for Question model."""
    
    @pytest.fixture
    def valid_question_data(self):
        """Valid question data for testing."""
        return {
            "question": "What is the capital of France?",
            "options": {
                "A": "London",
                "B": "Paris",
                "C": "Berlin",
                "D": "Madrid"
            },
            "correct_answer": "B",
            "difficulty": "easy",
            "evidence": {
                "lecture_name": "Geography.pdf",
                "slide_number": 3,
                "excerpt": "Paris is the capital of France."
            }
        }
    
    def test_valid_question(self, valid_question_data):
        """Test creating a valid question."""
        question = Question.model_validate(valid_question_data)
        
        assert "France" in question.question
        assert question.correct_answer == "B"
        assert question.difficulty == DifficultyLevel.EASY
    
    def test_question_adds_question_mark(self, valid_question_data):
        """Test that question mark is added if missing."""
        valid_question_data["question"] = "What is the capital of France"
        question = Question.model_validate(valid_question_data)
        
        assert question.question.endswith("?")
    
    def test_question_rejects_short_text(self, valid_question_data):
        """Test that very short questions are rejected."""
        valid_question_data["question"] = "What?"  # Too short
        
        with pytest.raises(ValidationError):
            Question.model_validate(valid_question_data)
    
    def test_get_correct_option_text(self, valid_question_data):
        """Test getting the correct answer text."""
        question = Question.model_validate(valid_question_data)
        
        assert question.get_correct_option_text() == "Paris"
    
    def test_is_correct(self, valid_question_data):
        """Test checking if an answer is correct."""
        question = Question.model_validate(valid_question_data)
        
        assert question.is_correct("B") is True
        assert question.is_correct("b") is True  # Case insensitive
        assert question.is_correct("A") is False
        assert question.is_correct("C") is False
    
    def test_question_with_explanation(self, valid_question_data):
        """Test question with optional explanation."""
        valid_question_data["explanation"] = "Paris is the capital city of France."
        question = Question.model_validate(valid_question_data)
        
        assert question.explanation == "Paris is the capital city of France."
    
    def test_question_without_explanation(self, valid_question_data):
        """Test question without explanation defaults to None."""
        question = Question.model_validate(valid_question_data)
        
        assert question.explanation is None
    
    def test_difficulty_levels(self, valid_question_data):
        """Test all difficulty levels are valid."""
        for level in ["easy", "medium", "hard"]:
            valid_question_data["difficulty"] = level
            question = Question.model_validate(valid_question_data)
            assert question.difficulty.value == level
    
    def test_invalid_difficulty(self, valid_question_data):
        """Test invalid difficulty is rejected."""
        valid_question_data["difficulty"] = "extreme"
        
        with pytest.raises(ValidationError):
            Question.model_validate(valid_question_data)
    
    def test_invalid_correct_answer(self, valid_question_data):
        """Test invalid correct answer is rejected."""
        valid_question_data["correct_answer"] = "E"  # Not A, B, C, or D
        
        with pytest.raises(ValidationError):
            Question.model_validate(valid_question_data)


class TestDifficultyLevel:
    """Tests for DifficultyLevel enum."""
    
    def test_enum_values(self):
        """Test enum has correct values."""
        assert DifficultyLevel.EASY.value == "easy"
        assert DifficultyLevel.MEDIUM.value == "medium"
        assert DifficultyLevel.HARD.value == "hard"


class TestAnswerChoice:
    """Tests for AnswerChoice enum."""
    
    def test_enum_values(self):
        """Test enum has correct values."""
        assert AnswerChoice.A.value == "A"
        assert AnswerChoice.B.value == "B"
        assert AnswerChoice.C.value == "C"
        assert AnswerChoice.D.value == "D"

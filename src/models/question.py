"""Question models for AI Quizzer.

Defines the core question structure matching the JSON schema in contracts/question-schema.json.
Follows Constitution Principle III: Strict JSON Schema Output.
"""

from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class DifficultyLevel(str, Enum):
    """Question difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class AnswerChoice(str, Enum):
    """Valid answer choices for MCQ."""
    A = "A"
    B = "B"
    C = "C"
    D = "D"


class Options(BaseModel):
    """Answer options for a question.
    
    All four options must be non-empty and distinct.
    """
    A: str = Field(..., min_length=1, max_length=500, description="Option A text")
    B: str = Field(..., min_length=1, max_length=500, description="Option B text")
    C: str = Field(..., min_length=1, max_length=500, description="Option C text")
    D: str = Field(..., min_length=1, max_length=500, description="Option D text")
    
    @field_validator("A", "B", "C", "D")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Strip leading/trailing whitespace from options."""
        return v.strip()
    
    def are_distinct(self) -> bool:
        """Check if all options are distinct."""
        options = [self.A, self.B, self.C, self.D]
        return len(set(options)) == 4
    
    def to_list(self) -> list[tuple[str, str]]:
        """Convert options to a list of (letter, text) tuples."""
        return [
            ("A", self.A),
            ("B", self.B),
            ("C", self.C),
            ("D", self.D),
        ]


class Evidence(BaseModel):
    """Source reference for a question.
    
    Links the question back to the original lecture material.
    Follows Constitution Principle V: Evidence-Based Learning.
    """
    lecture_name: str = Field(..., min_length=1, description="Original filename of the lecture")
    slide_number: int = Field(..., ge=1, description="Page or slide number (1-indexed)")
    excerpt: str = Field(..., min_length=1, description="Relevant text excerpt")
    
    @field_validator("excerpt")
    @classmethod
    def truncate_excerpt(cls, v: str) -> str:
        """Ensure excerpt doesn't exceed max length."""
        v = v.strip()
        if len(v) > 500:
            return v[:497] + "..."
        return v


class Question(BaseModel):
    """Generated MCQ question with evidence.
    
    Matches the JSON schema defined in contracts/question-schema.json.
    """
    question: str = Field(
        ..., 
        min_length=10, 
        max_length=1000, 
        description="The question text"
    )
    options: Options = Field(..., description="Four answer options A-D")
    correct_answer: Literal["A", "B", "C", "D"] = Field(
        ..., 
        description="The letter of the correct answer"
    )
    difficulty: DifficultyLevel = Field(..., description="Question difficulty level")
    evidence: Evidence = Field(..., description="Source reference from lecture")
    explanation: str | None = Field(
        default=None, 
        description="Optional explanation (generated on demand)"
    )
    
    @field_validator("question")
    @classmethod
    def clean_question(cls, v: str) -> str:
        """Clean up question text."""
        v = v.strip()
        # Ensure question ends with a question mark
        if not v.endswith("?"):
            v = v + "?"
        return v
    
    def get_correct_option_text(self) -> str:
        """Get the text of the correct answer option."""
        return getattr(self.options, self.correct_answer)
    
    def is_correct(self, answer: str) -> bool:
        """Check if the given answer is correct."""
        return answer.upper() == self.correct_answer
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "question": "What is the primary function of mitochondria?",
                    "options": {
                        "A": "Protein synthesis",
                        "B": "Energy production (ATP)",
                        "C": "DNA replication",
                        "D": "Waste removal"
                    },
                    "correct_answer": "B",
                    "difficulty": "medium",
                    "evidence": {
                        "lecture_name": "Cell Biology Lecture 3.pdf",
                        "slide_number": 12,
                        "excerpt": "Mitochondria are the powerhouse of the cell, responsible for producing ATP through cellular respiration."
                    }
                }
            ]
        }
    }

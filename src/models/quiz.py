"""Quiz session model for AI Quizzer.

Tracks a user's quiz attempt with questions, answers, and scoring.
"""

from datetime import datetime
from uuid import uuid4
from pydantic import BaseModel, Field, computed_field

from src.models.question import Question, DifficultyLevel


class QuizSession(BaseModel):
    """A user's quiz attempt.
    
    Tracks the questions presented, answers given, and scoring.
    """
    id: str = Field(default_factory=lambda: str(uuid4()), description="Session identifier")
    questions: list[Question] = Field(..., min_length=1, description="Questions in this quiz")
    difficulty_mix: str = Field(default="mixed", description="Difficulty setting used")
    current_index: int = Field(default=0, ge=0, description="Current question position (0-based)")
    answers: dict[int, str] = Field(
        default_factory=dict, 
        description="User answers: {question_index: answer_choice}"
    )
    started_at: datetime = Field(
        default_factory=datetime.now, 
        description="Session start time"
    )
    completed_at: datetime | None = Field(default=None, description="Session end time")
    
    @computed_field
    @property
    def question_count(self) -> int:
        """Total number of questions in the quiz."""
        return len(self.questions)
    
    @computed_field
    @property
    def answered_count(self) -> int:
        """Number of questions answered."""
        return len(self.answers)
    
    @computed_field
    @property
    def score(self) -> int:
        """Count of correct answers."""
        correct = 0
        for idx, answer in self.answers.items():
            if idx < len(self.questions):
                if self.questions[idx].is_correct(answer):
                    correct += 1
        return correct
    
    @computed_field
    @property
    def score_percentage(self) -> float:
        """Score as a percentage."""
        if not self.answers:
            return 0.0
        return (self.score / len(self.answers)) * 100
    
    @property
    def is_complete(self) -> bool:
        """Check if all questions have been answered."""
        return len(self.answers) == len(self.questions)
    
    @property
    def current_question(self) -> Question | None:
        """Get the current question."""
        if 0 <= self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None
    
    def answer_current(self, choice: str) -> bool:
        """Answer the current question and check if correct.
        
        Args:
            choice: The answer choice (A, B, C, or D)
            
        Returns:
            True if the answer is correct, False otherwise
        """
        if self.current_question is None:
            raise ValueError("No current question to answer")
        
        self.answers[self.current_index] = choice.upper()
        return self.current_question.is_correct(choice)
    
    def next_question(self) -> Question | None:
        """Move to the next question and return it."""
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            return self.current_question
        return None
    
    def previous_question(self) -> Question | None:
        """Move to the previous question and return it."""
        if self.current_index > 0:
            self.current_index -= 1
            return self.current_question
        return None
    
    def get_answer(self, index: int) -> str | None:
        """Get the user's answer for a specific question index."""
        return self.answers.get(index)
    
    def is_answered(self, index: int) -> bool:
        """Check if a specific question has been answered."""
        return index in self.answers
    
    def complete(self) -> None:
        """Mark the quiz session as complete."""
        self.completed_at = datetime.now()
    
    def get_results_summary(self) -> dict:
        """Get a summary of quiz results."""
        results = {
            "total_questions": self.question_count,
            "answered": self.answered_count,
            "correct": self.score,
            "incorrect": self.answered_count - self.score,
            "percentage": self.score_percentage,
            "difficulty": self.difficulty_mix,
            "duration_seconds": None,
        }
        
        if self.completed_at:
            duration = self.completed_at - self.started_at
            results["duration_seconds"] = duration.total_seconds()
        
        return results
    
    def get_difficulty_breakdown(self) -> dict[str, dict]:
        """Get score breakdown by difficulty level."""
        breakdown = {
            level.value: {"total": 0, "correct": 0}
            for level in DifficultyLevel
        }
        
        for idx, question in enumerate(self.questions):
            level = question.difficulty.value
            breakdown[level]["total"] += 1
            
            if idx in self.answers and question.is_correct(self.answers[idx]):
                breakdown[level]["correct"] += 1
        
        return breakdown

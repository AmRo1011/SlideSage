"""Question generator for AI Quizzer.

Generates MCQ questions from lecture content using LLM.
Follows Constitution Principles III (Strict JSON Schema) and V (Evidence-Based Learning).
"""

from typing import Optional
from pydantic import ValidationError

from src.generators.llm_client import LLMClient, LLMError
from src.generators.prompts import (
    QUESTION_GENERATION_SYSTEM_PROMPT,
    EXPLANATION_SYSTEM_PROMPT,
    TRANSLATION_SYSTEM_PROMPT,
    get_question_generation_prompt,
    get_explanation_prompt,
    get_question_translation_prompt,
    get_explanation_translation_prompt,
)
from src.models.lecture import Lecture
from src.models.question import Question, DifficultyLevel


class QuestionGenerationError(Exception):
    """Raised when question generation fails."""
    pass


class QuestionGenerator:
    """Generates MCQ questions from lecture content using LLM.
    
    Validates all generated questions against the strict JSON schema
    before returning them.
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """Initialize the question generator.
        
        Args:
            llm_client: Optional LLM client instance. If not provided,
                        a new one will be created.
        """
        self.llm_client = llm_client or LLMClient()
    
    def generate(
        self,
        lectures: list[Lecture],
        num_questions: int = 10,
        difficulty: str = "mixed"
    ) -> list[Question]:
        """Generate questions from lecture content.
        
        Args:
            lectures: List of Lecture objects with extracted content
            num_questions: Number of questions to generate
            difficulty: Difficulty level (easy, medium, hard, or mixed)
            
        Returns:
            List of validated Question objects
            
        Raises:
            QuestionGenerationError: If generation or validation fails
        """
        # Validate inputs
        if not lectures:
            raise QuestionGenerationError("No lectures provided")
        
        if num_questions < 1:
            raise QuestionGenerationError("Number of questions must be at least 1")
        
        if difficulty not in ["easy", "medium", "hard", "mixed"]:
            raise QuestionGenerationError(f"Invalid difficulty: {difficulty}")
        
        # Combine lecture content
        combined_content = self._combine_lecture_content(lectures)
        
        if not combined_content.strip():
            raise QuestionGenerationError("No text content found in lectures")
        
        # Get the primary lecture name (for evidence)
        primary_lecture = lectures[0].filename
        
        # Generate questions using LLM
        user_prompt = get_question_generation_prompt(
            lecture_content=combined_content,
            lecture_name=primary_lecture,
            num_questions=num_questions,
            difficulty=difficulty
        )
        
        try:
            raw_questions = self.llm_client.generate_json(
                system_prompt=QUESTION_GENERATION_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                max_tokens=4096,
                temperature=0.7,
                max_retries=3
            )
        except LLMError as e:
            raise QuestionGenerationError(f"LLM generation failed: {str(e)}") from e
        
        # Handle both list and wrapped responses
        if isinstance(raw_questions, dict):
            # Some models wrap in {"questions": [...]}
            if "questions" in raw_questions:
                raw_questions = raw_questions["questions"]
            else:
                raw_questions = [raw_questions]
        
        if not isinstance(raw_questions, list):
            raise QuestionGenerationError("LLM did not return a list of questions")
        
        # Validate and convert to Question objects
        questions = self._validate_questions(raw_questions, lectures)
        
        if not questions:
            raise QuestionGenerationError("No valid questions generated")
        
        return questions
    
    def generate_explanation(self, question: Question) -> str:
        """Generate an explanation for why an answer is correct.
        
        Args:
            question: The Question to explain
            
        Returns:
            Explanation text
            
        Raises:
            QuestionGenerationError: If explanation generation fails
        """
        user_prompt = get_explanation_prompt(
            question=question.question,
            options={
                "A": question.options.A,
                "B": question.options.B,
                "C": question.options.C,
                "D": question.options.D,
            },
            correct_answer=question.correct_answer,
            evidence_excerpt=question.evidence.excerpt
        )
        
        try:
            explanation = self.llm_client.generate(
                system_prompt=EXPLANATION_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                max_tokens=500,
                temperature=0.5,
                json_mode=False
            )
            return explanation.strip()
        except LLMError as e:
            raise QuestionGenerationError(f"Failed to generate explanation: {str(e)}") from e
    
    def translate_question(self, question: Question) -> dict:
        """Translate a question and its options to Arabic.
        
        Args:
            question: The Question to translate
            
        Returns:
            Dictionary with translated question and options
            
        Raises:
            QuestionGenerationError: If translation fails
        """
        user_prompt = get_question_translation_prompt(
            question=question.question,
            options={
                "A": question.options.A,
                "B": question.options.B,
                "C": question.options.C,
                "D": question.options.D,
            }
        )
        
        try:
            result = self.llm_client.generate_json(
                system_prompt=TRANSLATION_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                max_tokens=1000,
                temperature=0.3,
                max_retries=2
            )
            
            # Ensure we have the expected structure
            if isinstance(result, dict) and "question" in result and "options" in result:
                return result
            else:
                raise QuestionGenerationError("Invalid translation response format")
                
        except LLMError as e:
            raise QuestionGenerationError(f"Failed to translate question: {str(e)}") from e
    
    def translate_explanation(self, explanation: str) -> str:
        """Translate an explanation to Arabic.
        
        Args:
            explanation: The explanation text in English
            
        Returns:
            Translated explanation in Arabic
            
        Raises:
            QuestionGenerationError: If translation fails
        """
        user_prompt = get_explanation_translation_prompt(explanation)
        
        try:
            translation = self.llm_client.generate(
                system_prompt=TRANSLATION_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                max_tokens=500,
                temperature=0.3,
                json_mode=False
            )
            return translation.strip()
        except LLMError as e:
            raise QuestionGenerationError(f"Failed to translate explanation: {str(e)}") from e
    
    def _combine_lecture_content(self, lectures: list[Lecture]) -> str:
        """Combine content from multiple lectures.
        
        Args:
            lectures: List of Lecture objects
            
        Returns:
            Combined text content with slide markers
        """
        parts = []
        
        for lecture in lectures:
            if lecture.total_content_pages > 0:
                parts.append(f"=== {lecture.filename} ===")
                parts.append(lecture.get_all_text())
        
        return "\n\n".join(parts)
    
    def _validate_questions(
        self, 
        raw_questions: list[dict],
        lectures: list[Lecture]
    ) -> list[Question]:
        """Validate and convert raw question data to Question objects.
        
        Args:
            raw_questions: List of raw question dictionaries from LLM
            lectures: Source lectures for context
            
        Returns:
            List of validated Question objects
        """
        validated = []
        lecture_names = {l.filename for l in lectures}
        
        for raw_q in raw_questions:
            try:
                # Validate against Pydantic model
                question = Question.model_validate(raw_q)
                
                # Additional validation
                if not question.options.are_distinct():
                    # Skip questions with duplicate options
                    continue
                
                # Fix lecture name if needed
                if question.evidence.lecture_name not in lecture_names:
                    # Use the first lecture's name as fallback
                    question.evidence.lecture_name = lectures[0].filename
                
                validated.append(question)
                
            except ValidationError:
                # Skip invalid questions
                continue
        
        return validated

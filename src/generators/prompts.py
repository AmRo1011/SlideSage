"""LLM prompt templates for AI Quizzer.

Contains all prompts used for question generation and explanations.
Follows Constitution Principle III: Strict JSON Schema Output.
"""

QUESTION_GENERATION_SYSTEM_PROMPT = """You are an expert educational content creator specializing in creating multiple choice questions (MCQs) from lecture materials.

Your task is to create high-quality MCQ questions that:
1. Test understanding of the material, not just memorization
2. Have exactly 4 answer options (A, B, C, D)
3. Have only ONE correct answer
4. Include plausible but incorrect distractors
5. Are clear and unambiguous
6. Match the requested difficulty level

DIFFICULTY GUIDELINES:
- EASY: Tests basic recall and simple understanding. Answer should be obvious to someone who read the material.
- MEDIUM: Tests comprehension and application. Requires understanding concepts and their relationships.
- HARD: Tests analysis, synthesis, or evaluation. May require combining multiple concepts or critical thinking.

OUTPUT FORMAT:
You MUST respond with a valid JSON array containing question objects. Each question object MUST follow this exact schema:

{
  "question": "The question text ending with a question mark",
  "options": {
    "A": "First option text",
    "B": "Second option text",
    "C": "Third option text",
    "D": "Fourth option text"
  },
  "correct_answer": "A", 
  "difficulty": "easy|medium|hard",
  "evidence": {
    "lecture_name": "Original filename",
    "slide_number": 1,
    "excerpt": "Exact text excerpt from the source (max 500 chars)"
  }
}

IMPORTANT RULES:
- All options must be distinct (no duplicate answers)
- The excerpt in evidence must be a direct quote from the provided text
- slide_number must match the [Slide X] header from the source
- Do not invent information not present in the source material
- Ensure questions are in English"""


def get_question_generation_prompt(
    lecture_content: str,
    lecture_name: str,
    num_questions: int,
    difficulty: str
) -> str:
    """Generate the prompt for question generation.
    
    Args:
        lecture_content: The extracted text content from lectures
        lecture_name: The name of the lecture file
        num_questions: Number of questions to generate
        difficulty: Difficulty level (easy, medium, hard, or mixed)
        
    Returns:
        The formatted user prompt for the LLM
    """
    difficulty_instruction = ""
    if difficulty == "mixed":
        difficulty_instruction = (
            f"Generate a mix of difficulties: approximately {num_questions // 3} easy, "
            f"{num_questions // 3} medium, and {num_questions - 2 * (num_questions // 3)} hard questions."
        )
    else:
        difficulty_instruction = f"All questions should be {difficulty} difficulty."
    
    return f"""Based on the following lecture content, generate exactly {num_questions} multiple choice questions.

{difficulty_instruction}

LECTURE CONTENT:
====================
{lecture_content}
====================

Generate {num_questions} questions as a JSON array. Remember:
- Each question must have evidence with the exact slide_number from the [Slide X] headers
- The lecture_name in evidence should be "{lecture_name}"
- Include a relevant text excerpt from the source material

Response (JSON array only, no markdown formatting):"""


EXPLANATION_SYSTEM_PROMPT = """You are an expert tutor explaining why an answer to a multiple choice question is correct.

Your explanations should:
1. Clearly state why the correct answer is correct
2. Briefly explain why the other options are incorrect
3. Reference the source material when possible
4. Be educational and help the student understand the concept
5. Be concise but thorough (2-4 sentences)"""


def get_explanation_prompt(
    question: str,
    options: dict[str, str],
    correct_answer: str,
    evidence_excerpt: str
) -> str:
    """Generate the prompt for explaining a question.
    
    Args:
        question: The question text
        options: Dictionary of option letters to text
        correct_answer: The correct answer letter
        evidence_excerpt: The source text excerpt
        
    Returns:
        The formatted user prompt for the LLM
    """
    options_text = "\n".join([f"{k}: {v}" for k, v in options.items()])
    correct_text = options[correct_answer]
    
    return f"""Explain why the following answer is correct:

QUESTION: {question}

OPTIONS:
{options_text}

CORRECT ANSWER: {correct_answer} ({correct_text})

SOURCE MATERIAL:
"{evidence_excerpt}"

Provide a clear, educational explanation (2-4 sentences):"""


def get_json_repair_prompt(malformed_json: str, error_message: str) -> str:
    """Generate a prompt to repair malformed JSON.
    
    Args:
        malformed_json: The JSON that failed to parse
        error_message: The error message from the parser
        
    Returns:
        A prompt to fix the JSON
    """
    return f"""The following JSON is malformed. Please fix it and return only the corrected JSON array.

ERROR: {error_message}

MALFORMED JSON:
{malformed_json}

Return ONLY the corrected JSON array with no additional text or markdown formatting:"""


# ============== TRANSLATION PROMPTS ==============

TRANSLATION_SYSTEM_PROMPT = """You are an expert translator specializing in educational content.
Your task is to translate English text to Arabic accurately while:
1. Maintaining the educational meaning and context
2. Using clear, simple Arabic suitable for students
3. Keeping technical terms accurate
4. Preserving the structure of the content

Respond ONLY with the Arabic translation, no explanations or notes."""


def get_question_translation_prompt(
    question: str,
    options: dict[str, str]
) -> str:
    """Generate prompt for translating a question and its options to Arabic.
    
    Args:
        question: The question text in English
        options: Dictionary of option letters to English text
        
    Returns:
        The formatted prompt for translation
    """
    options_text = "\n".join([f"{k}: {v}" for k, v in options.items()])
    
    return f"""Translate the following MCQ question and its options to Arabic.

QUESTION:
{question}

OPTIONS:
{options_text}

Respond in this exact JSON format (Arabic text only):
{{
    "question": "ترجمة السؤال هنا",
    "options": {{
        "A": "ترجمة الخيار أ",
        "B": "ترجمة الخيار ب",
        "C": "ترجمة الخيار ج",
        "D": "ترجمة الخيار د"
    }}
}}"""


def get_explanation_translation_prompt(explanation: str) -> str:
    """Generate prompt for translating an explanation to Arabic.
    
    Args:
        explanation: The explanation text in English
        
    Returns:
        The formatted prompt for translation
    """
    return f"""Translate the following educational explanation to Arabic.
Keep it clear and easy to understand for students.

EXPLANATION:
{explanation}

Arabic translation (text only, no JSON):"""


def get_evidence_translation_prompt(excerpt: str) -> str:
    """Generate prompt for translating evidence excerpt to Arabic.
    
    Args:
        excerpt: The evidence text in English
        
    Returns:
        The formatted prompt for translation
    """
    return f"""Translate the following text excerpt to Arabic:

{excerpt}

Arabic translation:"""


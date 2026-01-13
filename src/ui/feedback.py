"""Feedback and evidence components for AI Quizzer.

Renders answer feedback and source evidence.
Follows Constitution Principles V (Evidence-Based Learning) and VI (UX Excellence).
"""

import streamlit as st

from src.models.question import Question


def render_feedback(question: Question, user_answer: str, is_correct: bool) -> None:
    """Render answer feedback.
    
    Args:
        question: The Question that was answered
        user_answer: The user's selected answer
        is_correct: Whether the answer was correct
    """
    if is_correct:
        st.markdown("""
        <div style="
            background-color: #d1fae5;
            border-left: 4px solid #10b981;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        ">
            <h4 style="color: #059669; margin: 0;">✅ Correct!</h4>
            <p style="color: #065f46; margin: 0.5rem 0 0 0;">Great job! You got this one right.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        correct_text = question.get_correct_option_text()
        st.markdown(f"""
        <div style="
            background-color: #fee2e2;
            border-left: 4px solid #ef4444;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        ">
            <h4 style="color: #dc2626; margin: 0;">❌ Incorrect</h4>
            <p style="color: #991b1b; margin: 0.5rem 0 0 0;">
                The correct answer is <strong>{question.correct_answer}</strong>: {correct_text}
            </p>
        </div>
        """, unsafe_allow_html=True)


def render_evidence(question: Question) -> None:
    """Render the source evidence for a question.
    
    Args:
        question: The Question with evidence to display
    """
    evidence = question.evidence
    
    st.markdown("""
    <div style="
        background-color: #f3f4f6;
        border: 1px solid #e5e7eb;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    ">
        <h5 style="color: #374151; margin: 0 0 0.5rem 0;">📖 Source Evidence</h5>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"**Lecture:** {evidence.lecture_name}")
    
    with col2:
        st.markdown(f"**Slide/Page:** {evidence.slide_number}")
    
    st.markdown("**Relevant Excerpt:**")
    st.markdown(f"> _{evidence.excerpt}_")


def render_explanation(question: Question, explanation: str | None) -> None:
    """Render the explanation for a question.
    
    Args:
        question: The Question being explained
        explanation: The explanation text (or None if not available)
    """
    if explanation:
        st.markdown(f"""
        <div style="
            background-color: #eef2ff;
            border: 1px solid #c7d2fe;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        ">
            <h5 style="color: #4338ca; margin: 0 0 0.5rem 0;">💡 Explanation</h5>
            <p style="color: #3730a3; margin: 0;">{explanation}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("💭 Click the '?' button to generate an explanation for this question.")


def render_explanation_button(
    question_key: str,
    on_click: callable
) -> bool:
    """Render the explanation request button.
    
    Args:
        question_key: Unique key for this question
        on_click: Callback when button is clicked
        
    Returns:
        True if button was clicked
    """
    return st.button(
        "❓ Why?",
        key=f"explain_{question_key}",
        help="Get an explanation for this answer",
        on_click=on_click
    )


def render_feedback_with_evidence(
    question: Question,
    user_answer: str,
    show_explanation: bool = False,
    explanation: str | None = None
) -> None:
    """Render complete feedback including evidence and optional explanation.
    
    Args:
        question: The Question that was answered
        user_answer: The user's selected answer
        show_explanation: Whether to show the explanation section
        explanation: The explanation text if available
    """
    is_correct = question.is_correct(user_answer)
    
    # Feedback
    render_feedback(question, user_answer, is_correct)
    
    # Evidence
    render_evidence(question)
    
    # Explanation
    if show_explanation:
        render_explanation(question, explanation)


def render_score_indicator(score: int, total: int) -> None:
    """Render a compact score indicator.
    
    Args:
        score: Number of correct answers
        total: Total number of answers
    """
    if total == 0:
        return
    
    percentage = (score / total) * 100
    
    if percentage >= 80:
        color = "#10b981"
    elif percentage >= 60:
        color = "#f59e0b"
    else:
        color = "#ef4444"
    
    st.markdown(f"""
    <div style="
        display: inline-block;
        background-color: {color}22;
        color: {color};
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: 600;
    ">
        Score: {score}/{total} ({percentage:.0f}%)
    </div>
    """, unsafe_allow_html=True)

"""Quiz display components for AI Quizzer.

Renders questions and quiz progress.
"""

import streamlit as st

from src.models.question import Question, DifficultyLevel
from src.models.quiz import QuizSession


def get_difficulty_badge(difficulty: DifficultyLevel) -> str:
    """Get HTML for a difficulty badge.
    
    Args:
        difficulty: The difficulty level
        
    Returns:
        HTML string for the badge
    """
    colors = {
        DifficultyLevel.EASY: "#10b981",
        DifficultyLevel.MEDIUM: "#f59e0b",
        DifficultyLevel.HARD: "#ef4444",
    }
    
    color = colors.get(difficulty, "#6b7280")
    label = difficulty.value.upper()
    
    return f'''
    <span style="
        background-color: {color};
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    ">{label}</span>
    '''


def render_question(
    question: Question,
    question_number: int,
    total_questions: int,
    on_answer_callback: callable,
    current_answer: str | None = None,
    show_feedback: bool = False
) -> str | None:
    """Render a single question with answer options.
    
    Args:
        question: The Question to render
        question_number: Current question number (1-indexed)
        total_questions: Total number of questions
        on_answer_callback: Callback when answer is selected
        current_answer: Previously selected answer if any
        show_feedback: Whether to show feedback after answering
        
    Returns:
        The selected answer or None
    """
    # Question header with number and difficulty
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.markdown(f"### Question {question_number} of {total_questions}")
    
    with col2:
        st.markdown(get_difficulty_badge(question.difficulty), unsafe_allow_html=True)
    
    # Question text
    st.markdown(f"**{question.question}**")
    
    st.divider()
    
    # Answer options
    options = question.options.to_list()
    
    selected = None
    
    for letter, text in options:
        # Determine button style based on current answer and feedback
        if current_answer and show_feedback:
            if letter == question.correct_answer:
                # Correct answer - always show green
                button_type = "primary"
                prefix = "✅ "
            elif letter == current_answer:
                # Wrong answer selected - show red
                prefix = "❌ "
                button_type = "secondary"
            else:
                prefix = ""
                button_type = "secondary"
        else:
            prefix = ""
            button_type = "primary" if letter == current_answer else "secondary"
        
        # Create unique key for each button
        button_key = f"answer_{question_number}_{letter}"
        
        if st.button(
            f"{prefix}{letter}. {text}",
            key=button_key,
            use_container_width=True,
            disabled=current_answer is not None
        ):
            selected = letter
            on_answer_callback(letter)
    
    return selected


def render_quiz_progress(session: QuizSession) -> None:
    """Render quiz progress bar and stats.
    
    Args:
        session: The current QuizSession
    """
    progress = session.answered_count / session.question_count
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Questions", f"{session.answered_count}/{session.question_count}")
    
    with col2:
        st.metric("Correct", session.score)
    
    with col3:
        if session.answered_count > 0:
            accuracy = (session.score / session.answered_count) * 100
            st.metric("Accuracy", f"{accuracy:.0f}%")
        else:
            st.metric("Accuracy", "-")
    
    st.progress(progress)


def render_quiz_complete(session: QuizSession) -> None:
    """Render quiz completion summary.
    
    Args:
        session: The completed QuizSession
    """
    st.balloons()
    
    st.markdown("## 🎉 Quiz Complete!")
    
    results = session.get_results_summary()
    
    # Score display
    score_percentage = results["percentage"]
    
    if score_percentage >= 80:
        grade_color = "#10b981"
        grade_emoji = "🌟"
        grade_text = "Excellent!"
    elif score_percentage >= 60:
        grade_color = "#f59e0b"
        grade_emoji = "👍"
        grade_text = "Good job!"
    else:
        grade_color = "#ef4444"
        grade_emoji = "📚"
        grade_text = "Keep studying!"
    
    st.markdown(f"""
    <div style="
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, {grade_color}22 0%, {grade_color}11 100%);
        border-radius: 1rem;
        margin: 1rem 0;
    ">
        <h1 style="font-size: 4rem; margin: 0;">{grade_emoji}</h1>
        <h2 style="color: {grade_color}; margin: 0.5rem 0;">{score_percentage:.0f}%</h2>
        <p style="font-size: 1.25rem; margin: 0;">{grade_text}</p>
        <p style="color: #6b7280; margin-top: 0.5rem;">
            {results['correct']} correct out of {results['total_questions']} questions
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Breakdown by difficulty
    st.subheader("📊 Breakdown by Difficulty")
    
    breakdown = session.get_difficulty_breakdown()
    
    cols = st.columns(3)
    
    for i, (level, data) in enumerate(breakdown.items()):
        with cols[i]:
            if data["total"] > 0:
                pct = (data["correct"] / data["total"]) * 100
                st.metric(
                    level.capitalize(),
                    f"{data['correct']}/{data['total']}",
                    f"{pct:.0f}%"
                )
            else:
                st.metric(level.capitalize(), "N/A")


def render_question_review(session: QuizSession) -> None:
    """Render a review of all questions and answers.
    
    Args:
        session: The completed QuizSession
    """
    st.subheader("📝 Question Review")
    
    for idx, question in enumerate(session.questions):
        user_answer = session.get_answer(idx)
        is_correct = question.is_correct(user_answer) if user_answer else False
        
        with st.expander(
            f"Q{idx + 1}: {'✅' if is_correct else '❌'} {question.question[:50]}...",
            expanded=not is_correct  # Expand wrong answers
        ):
            st.markdown(f"**{question.question}**")
            
            for letter, text in question.options.to_list():
                if letter == question.correct_answer:
                    st.markdown(f"✅ **{letter}. {text}** (Correct)")
                elif letter == user_answer:
                    st.markdown(f"❌ {letter}. {text} (Your answer)")
                else:
                    st.markdown(f"○ {letter}. {text}")
            
            # Show evidence
            st.markdown("---")
            st.markdown("**📖 Source:**")
            st.caption(
                f"{question.evidence.lecture_name} - Slide {question.evidence.slide_number}"
            )
            st.markdown(f"_{question.evidence.excerpt}_")

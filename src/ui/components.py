"""Reusable UI components for AI Quizzer.

Contains Streamlit components for file upload, configuration, and header.
"""

import streamlit as st
from typing import Any

from src.config import config


def render_header() -> None:
    """Render the application header."""
    st.set_page_config(
        page_title="AI Quizzer",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6b7280;
        margin-bottom: 2rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 0.5rem;
        font-weight: 600;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    .difficulty-easy {
        background-color: #10b981;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: 500;
    }
    .difficulty-medium {
        background-color: #f59e0b;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: 500;
    }
    .difficulty-hard {
        background-color: #ef4444;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: 500;
    }
    .correct-feedback {
        background-color: #d1fae5;
        border-left: 4px solid #10b981;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .incorrect-feedback {
        background-color: #fee2e2;
        border-left: 4px solid #ef4444;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .evidence-box {
        background-color: #f3f4f6;
        border: 1px solid #e5e7eb;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .explanation-box {
        background-color: #eef2ff;
        border: 1px solid #c7d2fe;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .question-card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 0.75rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<h1 class="main-header">📚 AI Quizzer</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Generate dynamic MCQ quizzes from your lecture materials</p>',
        unsafe_allow_html=True
    )


def render_file_uploader() -> list[Any]:
    """Render the file upload component.
    
    Returns:
        List of uploaded file objects
    """
    st.subheader("📄 Upload Lecture Materials")
    
    uploaded_files = st.file_uploader(
        "Upload PDF or PPTX files",
        type=["pdf", "pptx"],
        accept_multiple_files=True,
        help=f"Maximum file size: {config.MAX_FILE_SIZE_MB}MB per file"
    )
    
    if uploaded_files:
        # Validate file sizes
        valid_files = []
        for file in uploaded_files:
            if file.size > config.get_max_file_size_bytes():
                st.error(f"❌ File '{file.name}' is too large ({file.size / (1024*1024):.1f}MB)")
            else:
                valid_files.append(file)
                st.success(f"✅ {file.name} ({file.size / 1024:.1f}KB)")
        
        return valid_files
    
    return []


def render_quiz_config() -> tuple[int, str]:
    """Render the quiz configuration form.
    
    Returns:
        Tuple of (num_questions, difficulty)
    """
    st.subheader("⚙️ Quiz Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        num_questions = st.selectbox(
            "Number of Questions",
            options=[5, 10, 15, 20],
            index=1,  # Default to 10
            help="Select how many questions to generate"
        )
    
    with col2:
        difficulty = st.selectbox(
            "Difficulty Level",
            options=["mixed", "easy", "medium", "hard"],
            index=0,  # Default to mixed
            format_func=lambda x: x.capitalize(),
            help="Choose the difficulty level for questions"
        )
    
    return num_questions, difficulty


def render_loading_spinner(message: str = "Generating questions...") -> None:
    """Render a loading spinner with message.
    
    Args:
        message: The loading message to display
    """
    with st.spinner(message):
        st.empty()


def render_error(message: str) -> None:
    """Render an error message.
    
    Args:
        message: The error message to display
    """
    st.error(f"❌ {message}")


def render_success(message: str) -> None:
    """Render a success message.
    
    Args:
        message: The success message to display
    """
    st.success(f"✅ {message}")


def render_info(message: str) -> None:
    """Render an info message.
    
    Args:
        message: The info message to display
    """
    st.info(f"ℹ️ {message}")


def render_sidebar_config_check() -> bool:
    """Render configuration check in sidebar.
    
    Returns:
        True if configuration is valid, False otherwise
    """
    with st.sidebar:
        st.header("🔧 Configuration Status")
        
        is_valid, error = config.validate()
        
        if is_valid:
            st.success("✅ API Key configured")
            st.caption(f"Model: {config.LLM_MODEL}")
            st.caption(f"Base URL: {config.LLM_API_BASE[:30]}...")
            return True
        else:
            st.error("❌ Configuration needed")
            st.warning(error)
            st.markdown("""
            **Setup Instructions:**
            1. Copy `.env.example` to `.env`
            2. Add your LLM API key
            3. Restart the app
            """)
            return False

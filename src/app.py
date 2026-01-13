"""AI Quizzer - Main Streamlit Application.

Generates dynamic MCQ quizzes from lecture materials (PDF/PPTX).

Follows Constitution Principles:
- I. Security First: API keys from .env only
- III. Strict JSON Schema: Validated question output
- IV. Caching Strategy: Avoid regenerating questions
- V. Evidence-Based Learning: Show source for each question
- VI. UX Excellence: Instant feedback, explanations
"""

import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from typing import Optional
import io

from src.config import config
from src.extractors.base import get_extractor, ExtractionError
from src.generators.llm_client import LLMClient, LLMError
from src.generators.question_generator import QuestionGenerator, QuestionGenerationError
from src.models.lecture import Lecture
from src.models.question import Question
from src.models.quiz import QuizSession
from src.cache.question_cache import question_cache
from src.utils.hash_utils import compute_content_hash, compute_multi_file_hash
from src.ui.components import (
    render_header,
    render_file_uploader,
    render_quiz_config,
    render_sidebar_config_check,
    render_error,
    render_success,
    render_info,
)
from src.ui.quiz_display import (
    render_question,
    render_quiz_progress,
    render_quiz_complete,
    render_question_review,
    get_difficulty_badge,
)
from src.ui.feedback import (
    render_feedback_with_evidence,
    render_explanation_button,
)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "lectures" not in st.session_state:
        st.session_state.lectures = []
    
    if "quiz_session" not in st.session_state:
        st.session_state.quiz_session = None
    
    if "current_question_idx" not in st.session_state:
        st.session_state.current_question_idx = 0
    
    if "show_feedback" not in st.session_state:
        st.session_state.show_feedback = {}
    
    if "explanations" not in st.session_state:
        st.session_state.explanations = {}
    
    if "generating" not in st.session_state:
        st.session_state.generating = False
    
    # Translation state
    if "translations" not in st.session_state:
        st.session_state.translations = {}  # {question_idx: {question, options}}
    
    if "explanation_translations" not in st.session_state:
        st.session_state.explanation_translations = {}  # {question_idx: translated_text}
    
    if "show_translation" not in st.session_state:
        st.session_state.show_translation = {}  # {question_idx: bool}
    
    # Custom API Key state
    if "custom_api_key" not in st.session_state:
        st.session_state.custom_api_key = ""
    
    if "use_custom_key" not in st.session_state:
        st.session_state.use_custom_key = False
    
    # UI Language state (en = English, ar = Arabic)
    if "ui_language" not in st.session_state:
        st.session_state.ui_language = "en"


# UI Text translations
UI_TEXTS = {
    "en": {
        "app_title": "📚 SlideSage",
        "app_subtitle": "Generate dynamic MCQ quizzes from your lecture materials",
        "upload_title": "📄 Upload Lecture Materials",
        "upload_help": "Upload PDF or PPTX files",
        "config_title": "⚙️ Quiz Configuration",
        "num_questions": "Number of Questions",
        "difficulty": "Difficulty Level",
        "generate_btn": "🚀 Generate Quiz",
        "home_btn": "🏠 Home",
        "new_quiz_btn": "🔄 New Quiz",
        "previous_btn": "⬅️ Previous",
        "next_btn": "Next ➡️",
        "finish_btn": "🏁 Finish Quiz",
        "explain_btn": "❓ Why is this the answer?",
        "translate_btn": "🌍 Translate to Arabic",
        "translate_exp_btn": "🌍 Translate Explanation",
        "api_key_title": "🔑 Your API Key",
        "api_key_howto": "📖 How to get a free API Key?",
        "api_key_input": "🔐 Enter Groq API Key:",
        "api_key_placeholder": "gsk_xxxxxxxxxxxxxxxx",
        "api_key_help": "Optional - Use your own key if tokens run out",
        "use_custom_key": "Use my custom API key",
        "using_custom": "🔑 Using: Your custom key",
        "using_default": "🔑 Using: Default key",
        "cache_title": "📊 Cache Status",
        "cached_quizzes": "Cached quizzes",
        "cache_size": "Cache size",
        "clear_cache": "🗑️ Clear Cache",
        "cache_cleared": "Cache cleared!",
        "language": "🌐 Language",
        "config_status": "🔧 Configuration Status",
        "api_configured": "✅ API Key configured",
        "config_needed": "❌ Configuration needed",
        "question_of": "Question {current} of {total}",
        "correct": "✅ Correct!",
        "incorrect": "❌ Incorrect",
        "quiz_complete": "🎉 Quiz Complete!",
        "score": "Score",
        "accuracy": "Accuracy",
        "extracting": "Extracted {pages} pages with content from {files} file(s)",
        "generating": "🧠 Generating questions... This may take up to 30 seconds.",
        "translating": "🌍 Translating...",
        "loaded_cache": "Loaded {count} questions from cache!",
        "generated": "Generated {count} questions!",
        "no_quiz": "No quiz loaded. Please upload files and generate a quiz first.",
        "api_instructions": """
### Steps to get a free Groq API Key:

1. **Go to:** [console.groq.com/keys](https://console.groq.com/keys)

2. **Create an account** or sign in with Google/GitHub

3. **Click "Create API Key"**

4. **Copy the Key** (starts with `gsk_...`)

5. **Paste it below** 👇

---

⚡ **Groq Benefits:**
- ✅ Completely free
- ✅ Very fast
- ✅ No credit card needed
        """,
    },
    "ar": {
        "app_title": "📚 SlideSage",
        "app_subtitle": "انشئ اختبارات MCQ ديناميكية من ملفات المحاضرات",
        "upload_title": "📄 رفع ملفات المحاضرات",
        "upload_help": "ارفع ملفات PDF أو PPTX",
        "config_title": "⚙️ إعدادات الاختبار",
        "num_questions": "عدد الأسئلة",
        "difficulty": "مستوى الصعوبة",
        "generate_btn": "🚀 إنشاء الاختبار",
        "home_btn": "🏠 الرئيسية",
        "new_quiz_btn": "🔄 اختبار جديد",
        "previous_btn": "⬅️ السابق",
        "next_btn": "التالي ➡️",
        "finish_btn": "🏁 إنهاء الاختبار",
        "explain_btn": "❓ لماذا هذه الإجابة؟",
        "translate_btn": "🌍 ترجمة للعربية",
        "translate_exp_btn": "🌍 ترجمة الشرح",
        "api_key_title": "🔑 مفتاح API الخاص بك",
        "api_key_howto": "📖 كيف تحصل على API Key مجاني؟",
        "api_key_input": "🔐 أدخل Groq API Key:",
        "api_key_placeholder": "gsk_xxxxxxxxxxxxxxxx",
        "api_key_help": "اختياري - استخدم مفتاحك إذا انتهت التوكنز",
        "use_custom_key": "استخدم مفتاحي الخاص",
        "using_custom": "🔑 يستخدم: المفتاح الخاص بك",
        "using_default": "🔑 يستخدم: المفتاح الافتراضي",
        "cache_title": "📊 حالة الكاش",
        "cached_quizzes": "الاختبارات المحفوظة",
        "cache_size": "حجم الكاش",
        "clear_cache": "🗑️ مسح الكاش",
        "cache_cleared": "تم مسح الكاش!",
        "language": "🌐 اللغة",
        "config_status": "🔧 حالة الإعدادات",
        "api_configured": "✅ تم تكوين API Key",
        "config_needed": "❌ يحتاج تكوين",
        "question_of": "السؤال {current} من {total}",
        "correct": "✅ صحيح!",
        "incorrect": "❌ خطأ",
        "quiz_complete": "🎉 اكتمل الاختبار!",
        "score": "النتيجة",
        "accuracy": "الدقة",
        "extracting": "تم استخراج {pages} صفحة من {files} ملف(ات)",
        "generating": "🧠 جاري إنشاء الأسئلة... قد يستغرق حتى 30 ثانية.",
        "translating": "🌍 جاري الترجمة...",
        "loaded_cache": "تم تحميل {count} سؤال من الكاش!",
        "generated": "تم إنشاء {count} سؤال!",
        "no_quiz": "لا يوجد اختبار. يرجى رفع الملفات وإنشاء اختبار أولاً.",
        "api_instructions": """
### خطوات الحصول على Groq API Key مجاني:

1. **اذهب إلى:** [console.groq.com/keys](https://console.groq.com/keys)

2. **سجل حساب جديد** أو سجل دخول بـ Google/GitHub

3. **اضغط "Create API Key"**

4. **انسخ الـ Key** (يبدأ بـ `gsk_...`)

5. **الصقه هنا** 👇

---

⚡ **مميزات Groq:**
- ✅ مجاني بالكامل
- ✅ سريع جداً
- ✅ بدون بطاقة ائتمان
        """,
    }
}


def get_text(key: str) -> str:
    """Get UI text in current language."""
    lang = st.session_state.get("ui_language", "en")
    return UI_TEXTS.get(lang, UI_TEXTS["en"]).get(key, key)


def extract_lecture_content(uploaded_files: list) -> list[Lecture]:
    """Extract content from uploaded files.
    
    Args:
        uploaded_files: List of Streamlit uploaded file objects
        
    Returns:
        List of Lecture objects with extracted content
    """
    lectures = []
    
    for file in uploaded_files:
        try:
            # Get file content and hash
            file_bytes = file.read()
            file.seek(0)  # Reset for potential re-read
            file_hash = compute_content_hash(file_bytes)
            
            # Get the appropriate extractor
            extractor = get_extractor(file.name)
            
            # Extract content
            lecture = extractor.extract(
                file=io.BytesIO(file_bytes),
                filename=file.name,
                file_hash=file_hash
            )
            
            lectures.append(lecture)
            
        except ExtractionError as e:
            render_error(str(e))
        except Exception as e:
            render_error(f"Failed to process {file.name}: {str(e)}")
    
    return lectures


def generate_quiz(
    lectures: list[Lecture],
    num_questions: int,
    difficulty: str
) -> Optional[QuizSession]:
    """Generate a quiz from lectures.
    
    Args:
        lectures: List of Lecture objects
        num_questions: Number of questions to generate
        difficulty: Difficulty level
        
    Returns:
        QuizSession or None if generation fails
    """
    # Compute combined hash for caching
    file_hashes = [l.file_hash for l in lectures]
    combined_hash = compute_multi_file_hash(file_hashes)
    
    # Check cache first
    cached_questions = question_cache.get(combined_hash, difficulty, num_questions)
    
    if cached_questions:
        render_success(f"Loaded {len(cached_questions)} questions from cache!")
        return QuizSession(
            questions=cached_questions,
            difficulty_mix=difficulty
        )
    
    # Generate new questions
    try:
        generator = QuestionGenerator()
        
        with st.spinner("🧠 Generating questions... This may take up to 30 seconds."):
            questions = generator.generate(
                lectures=lectures,
                num_questions=num_questions,
                difficulty=difficulty
            )
        
        # Cache the results
        question_cache.set(combined_hash, difficulty, num_questions, questions)
        
        render_success(f"Generated {len(questions)} questions!")
        
        return QuizSession(
            questions=questions,
            difficulty_mix=difficulty
        )
        
    except QuestionGenerationError as e:
        render_error(f"Failed to generate questions: {str(e)}")
        return None
    except LLMError as e:
        render_error(f"LLM API error: {str(e)}")
        return None


def handle_answer(question_idx: int, answer: str):
    """Handle answer selection.
    
    Args:
        question_idx: Index of the question being answered
        answer: The selected answer
    """
    session = st.session_state.quiz_session
    if session:
        session.answers[question_idx] = answer
        st.session_state.show_feedback[question_idx] = True


def generate_explanation(question_idx: int):
    """Generate explanation for a question.
    
    Args:
        question_idx: Index of the question
    """
    session = st.session_state.quiz_session
    if not session or question_idx >= len(session.questions):
        return
    
    question = session.questions[question_idx]
    
    try:
        generator = QuestionGenerator()
        
        with st.spinner("💭 Generating explanation..."):
            explanation = generator.generate_explanation(question)
        
        st.session_state.explanations[question_idx] = explanation
        
    except Exception as e:
        st.session_state.explanations[question_idx] = f"Could not generate explanation: {str(e)}"


def translate_current_question(question_idx: int):
    """Translate the current question and options to Arabic.
    
    Args:
        question_idx: Index of the question
    """
    session = st.session_state.quiz_session
    if not session or question_idx >= len(session.questions):
        return
    
    question = session.questions[question_idx]
    
    try:
        generator = QuestionGenerator()
        
        with st.spinner("🌍 جاري الترجمة..."):
            translation = generator.translate_question(question)
        
        st.session_state.translations[question_idx] = translation
        st.session_state.show_translation[question_idx] = True
        
    except Exception as e:
        st.session_state.translations[question_idx] = {
            "question": f"فشلت الترجمة: {str(e)}",
            "options": {"A": "-", "B": "-", "C": "-", "D": "-"}
        }
        st.session_state.show_translation[question_idx] = True


def translate_current_explanation(question_idx: int):
    """Translate the explanation to Arabic.
    
    Args:
        question_idx: Index of the question
    """
    if question_idx not in st.session_state.explanations:
        return
    
    explanation = st.session_state.explanations[question_idx]
    
    try:
        generator = QuestionGenerator()
        
        with st.spinner("🌍 جاري ترجمة الشرح..."):
            translation = generator.translate_explanation(explanation)
        
        st.session_state.explanation_translations[question_idx] = translation
        
    except Exception as e:
        st.session_state.explanation_translations[question_idx] = f"فشلت الترجمة: {str(e)}"


def render_quiz_page():
    """Render the quiz taking page."""
    session = st.session_state.quiz_session
    
    if not session:
        render_info("No quiz loaded. Please upload files and generate a quiz first.")
        return
    
    # Check if quiz is complete
    if session.is_complete:
        render_quiz_complete(session)
        
        # Review questions
        st.divider()
        render_question_review(session)
        
        # New quiz button
        st.divider()
        if st.button("🔄 New Quiz", use_container_width=True):
            st.session_state.quiz_session = None
            st.session_state.show_feedback = {}
            st.session_state.explanations = {}
            st.session_state.current_question_idx = 0
            st.session_state.translations = {}
            st.session_state.explanation_translations = {}
            st.session_state.show_translation = {}
            st.rerun()
        
        return
    
    # Progress bar
    render_quiz_progress(session)
    
    st.divider()
    
    # Current question
    idx = st.session_state.current_question_idx
    question = session.questions[idx]
    current_answer = session.get_answer(idx)
    show_feedback = st.session_state.show_feedback.get(idx, False)
    
    # Question header
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.markdown(f"### Question {idx + 1} of {session.question_count}")
    
    with col2:
        st.markdown(get_difficulty_badge(question.difficulty), unsafe_allow_html=True)
    
    # Question text
    st.markdown(f"**{question.question}**")
    
    # Translation button and display for question
    show_trans = st.session_state.show_translation.get(idx, False)
    trans_data = st.session_state.translations.get(idx)
    
    if not show_trans:
        if st.button("🌍 ترجمة للعربية", key=f"translate_q_{idx}"):
            translate_current_question(idx)
            st.rerun()
    else:
        # Show translated question
        if trans_data:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #667eea22 0%, #764ba222 100%);
                border-right: 4px solid #667eea;
                padding: 1rem;
                border-radius: 0.5rem;
                margin: 0.5rem 0;
                direction: rtl;
                text-align: right;
            ">
                <strong style="color: #667eea;">🌍 الترجمة:</strong><br/>
                <strong>{trans_data.get('question', '')}</strong>
            </div>
            """, unsafe_allow_html=True)
    
    st.divider()
    
    # Answer options
    for letter, text in question.options.to_list():
        button_key = f"answer_{idx}_{letter}"
        
        # Determine button style
        if current_answer and show_feedback:
            if letter == question.correct_answer:
                label = f"✅ {letter}. {text}"
            elif letter == current_answer:
                label = f"❌ {letter}. {text}"
            else:
                label = f"○ {letter}. {text}"
        else:
            label = f"{letter}. {text}"
        
        if st.button(
            label,
            key=button_key,
            use_container_width=True,
            disabled=current_answer is not None
        ):
            handle_answer(idx, letter)
            st.rerun()
        
        # Show translated option if translation is active
        if show_trans and trans_data and "options" in trans_data:
            trans_option = trans_data["options"].get(letter, "")
            if trans_option:
                st.markdown(f"""
                <div style="
                    background-color: #f8f9fa;
                    padding: 0.5rem 1rem;
                    margin: -0.5rem 0 0.5rem 2rem;
                    border-radius: 0.25rem;
                    direction: rtl;
                    text-align: right;
                    font-size: 0.9rem;
                    color: #666;
                ">
                    ↳ {trans_option}
                </div>
                """, unsafe_allow_html=True)
    
    # Feedback section
    if current_answer and show_feedback:
        st.divider()
        
        is_correct = question.is_correct(current_answer)
        
        render_feedback_with_evidence(
            question=question,
            user_answer=current_answer,
            show_explanation=idx in st.session_state.explanations,
            explanation=st.session_state.explanations.get(idx)
        )
        
        # Explanation and translation buttons
        col_exp1, col_exp2 = st.columns(2)
        
        with col_exp1:
            if idx not in st.session_state.explanations:
                if st.button("❓ Why is this the answer?", key=f"explain_{idx}"):
                    generate_explanation(idx)
                    st.rerun()
            else:
                # Show translate explanation button if explanation exists and not translated
                if idx not in st.session_state.explanation_translations:
                    if st.button("🌍 ترجمة الشرح", key=f"translate_exp_{idx}"):
                        translate_current_explanation(idx)
                        st.rerun()
        
        # Show translated explanation if available
        if idx in st.session_state.explanation_translations:
            trans_exp = st.session_state.explanation_translations[idx]
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #10b98122 0%, #059b8522 100%);
                border-right: 4px solid #10b981;
                padding: 1rem;
                border-radius: 0.5rem;
                margin: 1rem 0;
                direction: rtl;
                text-align: right;
            ">
                <strong style="color: #10b981;">🌍 شرح الإجابة:</strong><br/>
                {trans_exp}
            </div>
            """, unsafe_allow_html=True)
        
        # Navigation
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            if idx > 0:
                if st.button("⬅️ Previous", use_container_width=True):
                    st.session_state.current_question_idx = idx - 1
                    st.rerun()
        
        with col2:
            if idx < session.question_count - 1:
                if st.button("Next ➡️", use_container_width=True, type="primary"):
                    st.session_state.current_question_idx = idx + 1
                    st.rerun()
            else:
                if st.button("🏁 Finish Quiz", use_container_width=True, type="primary"):
                    session.complete()
                    st.rerun()


def render_upload_page():
    """Render the upload and configuration page."""
    # File upload
    uploaded_files = render_file_uploader()
    
    if uploaded_files:
        # Quiz configuration
        st.divider()
        num_questions, difficulty = render_quiz_config()
        
        # Generate button
        st.divider()
        
        if st.button("🚀 Generate Quiz", use_container_width=True, type="primary"):
            # Extract content
            lectures = extract_lecture_content(uploaded_files)
            
            if lectures:
                st.session_state.lectures = lectures
                
                # Show extraction summary
                total_pages = sum(l.total_pages for l in lectures)
                content_pages = sum(l.total_content_pages for l in lectures)
                
                render_info(f"Extracted {content_pages} pages with content from {len(lectures)} file(s)")
                
                # Generate quiz
                quiz = generate_quiz(lectures, num_questions, difficulty)
                
                if quiz:
                    st.session_state.quiz_session = quiz
                    st.session_state.current_question_idx = 0
                    st.session_state.show_feedback = {}
                    st.session_state.explanations = {}
                    st.session_state.translations = {}
                    st.session_state.explanation_translations = {}
                    st.session_state.show_translation = {}
                    st.rerun()


def main():
    """Main application entry point."""
    # Initialize session state
    initialize_session_state()
    
    # Render header (includes CSS)
    render_header()
    
    # Check configuration in sidebar
    config_valid = render_sidebar_config_check()
    
    # Language selector at the top of sidebar
    with st.sidebar:
        st.header(get_text("language"))
        lang_options = {"English": "en", "العربية": "ar"}
        current_lang_name = "English" if st.session_state.ui_language == "en" else "العربية"
        
        selected_lang = st.selectbox(
            "Select Language",
            options=list(lang_options.keys()),
            index=0 if st.session_state.ui_language == "en" else 1,
            label_visibility="collapsed"
        )
        
        if lang_options[selected_lang] != st.session_state.ui_language:
            st.session_state.ui_language = lang_options[selected_lang]
            st.rerun()
    
    # Custom API Key section in sidebar
    with st.sidebar:
        st.divider()
        st.header(get_text("api_key_title"))
        
        # Toggle for using custom key
        use_custom = st.toggle(
            get_text("use_custom_key"),
            value=st.session_state.use_custom_key,
            help=get_text("api_key_help")
        )
        
        if use_custom != st.session_state.use_custom_key:
            st.session_state.use_custom_key = use_custom
            if not use_custom:
                config.set_custom_api_key("")
            st.rerun()
        
        # Show API key input only if toggle is on
        if st.session_state.use_custom_key:
            # Expander with instructions
            with st.expander(get_text("api_key_howto"), expanded=False):
                st.markdown(get_text("api_instructions"))
            
            # API Key input
            custom_key = st.text_input(
                get_text("api_key_input"),
                value=st.session_state.custom_api_key,
                type="password",
                placeholder=get_text("api_key_placeholder"),
                help=get_text("api_key_help")
            )
            
            # Update custom key if changed
            if custom_key != st.session_state.custom_api_key:
                st.session_state.custom_api_key = custom_key
                config.set_custom_api_key(custom_key)
                if custom_key:
                    st.success("✅ API Key saved!")
                    st.rerun()
            
            # Apply the custom key
            if st.session_state.custom_api_key:
                config.set_custom_api_key(st.session_state.custom_api_key)
                st.caption(get_text("using_custom"))
            else:
                st.caption(get_text("using_default"))
        else:
            config.set_custom_api_key("")
            st.caption(get_text("using_default"))
    
    # Cache stats in sidebar
    with st.sidebar:
        st.divider()
        st.header(get_text("cache_title"))
        stats = question_cache.get_cache_stats()
        st.caption(f"{get_text('cached_quizzes')}: {stats['entries']}")
        st.caption(f"{get_text('cache_size')}: {stats['total_size_mb']:.2f} MB")
        
        if stats['entries'] > 0:
            if st.button(get_text("clear_cache")):
                question_cache.clear()
                st.success(get_text("cache_cleared"))
    
    # Home button in sidebar (when in quiz mode)
    if st.session_state.quiz_session:
        with st.sidebar:
            st.divider()
            if st.button(get_text("home_btn"), use_container_width=True, type="secondary"):
                st.session_state.quiz_session = None
                st.session_state.show_feedback = {}
                st.session_state.explanations = {}
                st.session_state.current_question_idx = 0
                st.session_state.translations = {}
                st.session_state.explanation_translations = {}
                st.session_state.show_translation = {}
                st.rerun()
    
    # Main content
    if not config_valid:
        st.warning("⚠️ Please configure your LLM API key to use the app.")
        st.markdown("""
        ### Quick Setup
        
        1. Copy `.env.example` to `.env`:
           ```bash
           copy .env.example .env
           ```
        
        2. Edit `.env` and add your API key:
           ```
           LLM_API_KEY=your-actual-api-key
           ```
        
        3. Restart the app:
           ```bash
           streamlit run src/app.py
           ```
        """)
        return
    
    # Show quiz page or upload page
    if st.session_state.quiz_session:
        render_quiz_page()
    else:
        render_upload_page()


if __name__ == "__main__":
    main()

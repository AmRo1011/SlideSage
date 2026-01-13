# 📚 SlideSage

> **Smart Quiz Generator from Lecture Materials**

Generate dynamic MCQ quizzes from your PDF and PPTX lecture materials using AI. SlideSage extracts content from your slides, generates relevant questions, and provides instant feedback with explanations.

## ✨ Features

- 📄 **Multi-format Support**: Upload PDF and PPTX files
- 🧠 **AI-Powered Questions**: Generate MCQs using LLM (Groq/OpenAI compatible)
- 🎯 **Difficulty Levels**: Easy, Medium, Hard, or Mixed
- ✅ **Instant Feedback**: See if you're correct immediately
- 📖 **Evidence-Based**: Each question links to source slide/page
- ❓ **Explanations**: Get detailed explanations for answers
- 🌍 **Translation**: Translate questions and explanations to Arabic
- 🌐 **Bilingual UI**: Interface in English or Arabic
- 💾 **Smart Caching**: Avoid regenerating questions for same files
- 🔑 **Bring Your Own Key**: Use your own Groq API key

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/AmRo1011/SlideSage.git
cd SlideSage
```

### 2. Create Virtual Environment

```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
copy .env.example .env
# Edit .env and add your API key
```

### 5. Run the Application

```bash
streamlit run src/app.py
```

Open http://localhost:8501 in your browser.

## 🔧 Configuration

Edit `.env` file:

```env
# Groq API (recommended - free and fast)
LLM_API_KEY=gsk_your_api_key_here
LLM_API_BASE=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.3-70b-versatile

# Cache settings
CACHE_DIR=.cache
MAX_FILE_SIZE_MB=50
```

### Get a Free Groq API Key

1. Go to [console.groq.com/keys](https://console.groq.com/keys)
2. Sign up with Google/GitHub
3. Click "Create API Key"
4. Copy and paste in `.env` or in the app sidebar

## 📁 Project Structure

```
SlideSage/
├── src/
│   ├── app.py              # Main Streamlit application
│   ├── config.py           # Environment configuration
│   ├── extractors/         # PDF and PPTX extractors
│   ├── generators/         # LLM client and question generator
│   ├── models/             # Pydantic data models
│   ├── cache/              # Question caching
│   ├── ui/                 # UI components
│   └── utils/              # Utility functions
├── tests/                  # Test suite
├── specs/                  # Specifications and documentation
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
└── README.md
```

## 📖 Usage

1. **Upload Files**: Drag and drop PDF or PPTX lecture files
2. **Configure Quiz**: Select number of questions and difficulty
3. **Generate**: Click "Generate Quiz" and wait for AI
4. **Take Quiz**: Answer questions and get instant feedback
5. **Learn**: Read explanations and source evidence
6. **Translate**: Use the translation feature for Arabic

## 🛠️ Development

### Run Tests

```bash
pytest tests/ -v
```

### Code Quality

```bash
ruff check src/
mypy src/
```

## 📄 License

MIT License - Feel free to use and modify!

## 🙏 Credits

Built with:
- [Streamlit](https://streamlit.io/) - Web framework
- [PyMuPDF](https://pymupdf.readthedocs.io/) - PDF extraction
- [python-pptx](https://python-pptx.readthedocs.io/) - PPTX extraction
- [Groq](https://groq.com/) - Fast LLM inference
- [Pydantic](https://pydantic.dev/) - Data validation

---

Made with ❤️ by [AmRo1011](https://github.com/AmRo1011)

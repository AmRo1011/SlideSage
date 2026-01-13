# Quickstart: AI Quizzer

**Feature**: 001-ai-quizzer
**Date**: 2026-01-14

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- An LLM API key (OpenAI, Groq, or compatible provider)

## Setup Instructions

### 1. Clone and Navigate

```bash
cd ai-quizzer
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Copy the example environment file and add your API key:

```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

Edit `.env` and add your LLM API key:

```env
# Required
LLM_API_KEY=your-api-key-here

# Optional - defaults shown
LLM_API_BASE=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
CACHE_DIR=.cache
MAX_FILE_SIZE_MB=50
```

### 5. Run the Application

```bash
streamlit run src/app.py
```

The application will open in your default browser at `http://localhost:8501`.

---

## Quick Usage Guide

### 1. Upload Lecture Materials

- Click **"Browse files"** or drag and drop
- Supported formats: **PDF** (each page = slide) or **PPTX**
- Maximum file size: 50MB per file
- You can upload multiple files

### 2. Configure Quiz

- **Number of Questions**: 5, 10, or 20
- **Difficulty**: Easy, Medium, Hard, or Mixed
- Click **"Generate Quiz"**

### 3. Take the Quiz

- Read each question and click your answer (A, B, C, or D)
- **Instant feedback** shows if you're correct or incorrect
- **View evidence** from the lecture for each question
- Click the **"?"** button for a detailed explanation

### 4. Review Results

- See your final score
- Review all questions with correct answers
- Regenerate a new quiz or upload different materials

---

## Development Commands

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=src --cov-report=html

# Run linting
ruff check src/

# Format code
ruff format src/

# Type checking
mypy src/
```

---

## Project Structure

```
ai-quizzer/
├── src/                    # Application source code
│   ├── app.py              # Streamlit main entry
│   ├── config.py           # Environment configuration
│   ├── extractors/         # PDF/PPTX text extraction
│   ├── generators/         # LLM question generation
│   ├── models/             # Pydantic data models
│   ├── cache/              # Question caching
│   ├── ui/                 # Streamlit UI components
│   └── utils/              # Utility functions
├── tests/                  # Test suite
├── .env.example            # Environment template
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

---

## Troubleshooting

### "API Key not found"

Ensure your `.env` file exists and contains `LLM_API_KEY=your-key`.

### "Cannot extract text from PDF"

The PDF may contain scanned images. Ensure the document has selectable text.

### "File too large"

Maximum file size is 50MB. Split large presentations or use fewer files.

### "Rate limit exceeded"

Wait a moment and try again. The app respects LLM provider rate limits.

---

## Need Help?

Check the [specification](./spec.md) for detailed requirements or the [implementation plan](./plan.md) for technical details.

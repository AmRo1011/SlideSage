# Implementation Plan: AI Quizzer - Dynamic MCQ Generator

**Branch**: `001-ai-quizzer` | **Date**: 2026-01-14 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-ai-quizzer/spec.md`

## Summary

Build a Streamlit web application that generates dynamic English MCQ quizzes from lecture materials (PDF/PPTX). The system extracts text content from documents, uses an LLM to generate questions with varying difficulty levels, provides instant feedback on answers, displays source evidence, and offers explanations. Implements caching to avoid regenerating questions for unchanged content.

## Technical Context

**Language/Version**: Python 3.10+
**Primary Dependencies**: Streamlit, python-pptx, PyMuPDF (fitz), openai, pydantic, python-dotenv  
**Storage**: Local file-based caching (JSON files with pickle for complex objects)
**Testing**: pytest with pytest-cov
**Target Platform**: Windows/Linux/macOS with Python 3.10+
**Project Type**: Single project (Streamlit web app)
**Performance Goals**: Quiz generation within 30 seconds, answer feedback within 500ms, cached content loads within 2 seconds
**Constraints**: LLM API key from .env only, strict JSON schema validation, max 50MB file upload
**Scale/Scope**: Single user mode, local deployment

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Security First | ✅ PASS | API keys loaded from `.env` via python-dotenv, `.env` in `.gitignore` |
| II. Modular Architecture | ✅ PASS | Code organized under `src/` with clear module separation |
| III. Strict JSON Schema | ✅ PASS | Pydantic models enforce schema validation before display |
| IV. Caching Strategy | ✅ PASS | File-hash based caching with invalidation on content change |
| V. Evidence-Based Learning | ✅ PASS | All questions include lecture_name, slide_number, excerpt |
| VI. UX Excellence | ✅ PASS | Instant feedback, "?" button for explanations, difficulty indicators |

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-quizzer/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Technology decisions
├── data-model.md        # Entity definitions
├── quickstart.md        # Developer setup guide
├── contracts/           # API contracts (internal)
│   └── question-schema.json
├── checklists/
│   └── requirements.md
└── tasks.md             # Implementation tasks
```

### Source Code (repository root)

```text
src/
├── __init__.py
├── app.py                    # Streamlit main entry point
├── config.py                 # Environment configuration
├── extractors/
│   ├── __init__.py
│   ├── base.py               # Abstract extractor interface
│   ├── pdf_extractor.py      # PDF content extraction
│   └── pptx_extractor.py     # PPTX content extraction
├── generators/
│   ├── __init__.py
│   ├── llm_client.py         # LLM API client (OpenAI-compatible)
│   ├── question_generator.py # MCQ generation logic
│   └── prompts.py            # LLM prompt templates
├── models/
│   ├── __init__.py
│   ├── question.py           # Question, Evidence, Options models
│   ├── lecture.py            # Lecture, Slide models
│   └── quiz.py               # QuizSession model
├── cache/
│   ├── __init__.py
│   └── question_cache.py     # File-based caching logic
├── ui/
│   ├── __init__.py
│   ├── components.py         # Reusable Streamlit components
│   ├── quiz_display.py       # Quiz rendering logic
│   └── feedback.py           # Answer feedback UI
└── utils/
    ├── __init__.py
    ├── file_utils.py         # File handling utilities
    └── hash_utils.py         # File hashing for cache

tests/
├── __init__.py
├── conftest.py               # Pytest fixtures
├── test_extractors/
│   ├── test_pdf_extractor.py
│   └── test_pptx_extractor.py
├── test_generators/
│   └── test_question_generator.py
├── test_cache/
│   └── test_question_cache.py
└── test_models/
    └── test_question.py

.env.example                   # Template for environment variables
requirements.txt               # Python dependencies
README.md                      # Project documentation
```

**Structure Decision**: Single project structure selected (Option 1) because Streamlit is a self-contained web framework that doesn't require separate frontend/backend. All code in `src/` with modular organization following Constitution Principle II.

## Complexity Tracking

> No violations - all design decisions align with constitution principles.

| Decision | Rationale |
|----------|-----------|
| File-based cache vs database | Simplicity for single-user mode, no external dependencies |
| OpenAI-compatible API | Flexibility to use different LLM providers (OpenAI, Groq, local) |
| Pydantic for validation | Native Python, excellent JSON schema support, Streamlit-friendly |

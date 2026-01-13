<!--
Sync Impact Report:
- Version change: 0.0.0 → 1.0.0
- Added sections: All (initial constitution)
- Templates requiring updates: ✅ All templates verified compatible
- Follow-up TODOs: None
-->

# AI Quizzer Constitution

## Core Principles

### I. Security First (NON-NEGOTIABLE)
All sensitive credentials (LLM API keys, database passwords, third-party tokens) MUST be loaded from environment variables via `.env` file. Hardcoding secrets in source code is strictly forbidden. The `.env` file MUST be listed in `.gitignore` and never committed to version control.

**Rationale**: Prevents credential leaks and ensures secure deployment across environments.

### II. Modular Architecture
All application code MUST reside under `src/` with clear separation of concerns:
- `src/extractors/` - Document parsing (PDF, PPTX)
- `src/generators/` - LLM-based question generation
- `src/models/` - Data models and schemas
- `src/cache/` - Caching layer
- `src/ui/` - Streamlit UI components
- `src/utils/` - Shared utilities

Each module MUST be independently testable with clear interfaces.

**Rationale**: Enables maintainability, testability, and future extensibility.

### III. Strict JSON Schema Output (NON-NEGOTIABLE)
LLM-generated questions MUST conform to a strict JSON schema:
```json
{
  "question": "string",
  "options": {
    "A": "string",
    "B": "string", 
    "C": "string",
    "D": "string"
  },
  "correct_answer": "A|B|C|D",
  "difficulty": "easy|medium|hard",
  "evidence": {
    "lecture_name": "string",
    "slide_number": "integer",
    "excerpt": "string"
  }
}
```
The system MUST validate generated content against this schema before presenting to users.

**Rationale**: Ensures consistent data structure for UI rendering and user experience.

### IV. Caching Strategy
The system MUST implement caching to avoid regenerating questions for the same lecture content:
- Cache key MUST include: file hash + difficulty + question type
- Cache MUST be invalidated when source files are modified
- Cache storage SHOULD use local file system (JSON/pickle)

**Rationale**: Reduces API costs and improves response times for repeated queries.

### V. Evidence-Based Learning
Every generated question MUST include traceable evidence:
- Lecture name (original filename)
- Slide/page number (1-indexed)
- Exact text excerpt from source material

The UI MUST display this evidence when showing correct/incorrect feedback.

**Rationale**: Enables students to verify answers and learn from source materials.

### VI. User Experience Excellence
- Answer selection MUST trigger instant feedback (Correct/Incorrect)
- Each question MUST have a "?" button for explanation
- Difficulty levels (easy/medium/hard) MUST visually distinguish question complexity
- UI MUST be responsive and accessible

**Rationale**: Creates an engaging and effective learning experience.

## Technology Stack

- **Framework**: Streamlit (Python web app)
- **Language**: Python 3.10+
- **PDF Processing**: PyMuPDF (fitz) or pdfplumber
- **PPTX Processing**: python-pptx
- **LLM Integration**: OpenAI-compatible API (via python-dotenv for keys)
- **Caching**: Local file-based caching with hashlib
- **Data Validation**: Pydantic for schema validation

## Development Workflow

1. **Feature Development**: Follow TDD where practical - write tests for critical paths
2. **Code Review**: All changes affecting LLM prompts or schema MUST be reviewed
3. **Environment**: Use virtual environments (venv/conda)
4. **Dependencies**: Maintain `requirements.txt` with pinned versions

## Governance

This constitution supersedes all ad-hoc practices. Any changes to core principles require:
1. Documentation of the proposed change
2. Impact analysis on existing features
3. Update to this constitution with version increment

All development MUST verify compliance with these principles before merging.

**Version**: 1.0.0 | **Ratified**: 2026-01-14 | **Last Amended**: 2026-01-14

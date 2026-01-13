# Research: AI Quizzer Technology Decisions

**Feature**: 001-ai-quizzer
**Date**: 2026-01-14

## Technology Decisions

### 1. PDF Extraction Library

**Decision**: PyMuPDF (fitz)

**Rationale**:
- Fast performance for extracting text from PDF pages
- Provides page-by-page access (treats pages as "slides")
- Handles various PDF formats reliably
- Well-maintained with active community

**Alternatives Considered**:
- `pdfplumber`: Good for tables but slower for pure text extraction
- `PyPDF2`: Less reliable text extraction, encoding issues
- `pdfminer.six`: More complex API, overkill for our needs

---

### 2. PPTX Extraction Library

**Decision**: python-pptx

**Rationale**:
- Official Microsoft PowerPoint format support
- Direct access to slide content and structure
- Extracts text from shapes, text boxes, and placeholders
- Mature library with good documentation

**Alternatives Considered**:
- `Aspose.Slides`: Commercial license required
- Manual XML parsing: Too complex and error-prone

---

### 3. LLM Integration

**Decision**: OpenAI-compatible API (httpx/openai library)

**Rationale**:
- Standard interface works with OpenAI, Azure OpenAI, Groq, local LLMs
- Easy API key configuration via environment variables
- JSON mode support for structured output
- Wide community support and documentation

**Alternatives Considered**:
- LangChain: Too heavy for our single-purpose use case
- Direct HTTP requests: Less error handling, more boilerplate

---

### 4. Data Validation

**Decision**: Pydantic v2

**Rationale**:
- Native Python dataclasses-like syntax
- JSON schema generation and validation
- Excellent integration with FastAPI-like patterns
- Type hints for IDE support

**Alternatives Considered**:
- `dataclasses` + `jsonschema`: More manual validation code
- `attrs`: Less JSON schema support out of the box

---

### 5. Caching Strategy

**Decision**: Local file-based cache (JSON + pickle)

**Rationale**:
- Simple for single-user deployment
- No external dependencies (Redis, database)
- File hash as cache key enables automatic invalidation
- JSON for question data (human-readable), pickle for complex objects

**Alternatives Considered**:
- SQLite: Overkill for simple key-value caching
- Redis: Requires external service
- Memory-only: Lost on app restart

---

### 6. Web Framework

**Decision**: Streamlit

**Rationale**:
- User requirement - explicitly requested
- Rapid development for data/ML applications
- Built-in file upload, session state, reactive updates
- No JavaScript required

**Alternatives Considered**:
- None - Streamlit was specified in requirements

---

## Resolved Clarifications

| Item | Resolution |
|------|------------|
| LLM Provider | OpenAI-compatible API, user provides key in `.env` |
| File size limit | 50MB maximum upload |
| Supported languages | English only (question generation) |
| Authentication | None (single-user mode) |
| Deployment | Local Python environment |

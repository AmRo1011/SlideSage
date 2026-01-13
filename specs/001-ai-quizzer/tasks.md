# Tasks: AI Quizzer - Dynamic MCQ Generator

**Input**: Design documents from `/specs/001-ai-quizzer/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅, quickstart.md ✅

**Tests**: Tests included for critical paths (question generation, extraction, caching).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure) ✅

**Purpose**: Project initialization and basic structure

- [x] T001 Create project directory structure per implementation plan
- [x] T002 [P] Create requirements.txt with dependencies (streamlit, python-pptx, pymupdf, openai, pydantic, python-dotenv, pytest)
- [x] T003 [P] Create .env.example template file with LLM_API_KEY, LLM_API_BASE, LLM_MODEL, CACHE_DIR, MAX_FILE_SIZE_MB
- [x] T004 [P] Create .gitignore with .env, __pycache__, .cache/, venv/, *.pyc
- [x] T005 [P] Create README.md with project overview and setup instructions

---

## Phase 2: Foundational (Blocking Prerequisites) ✅

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

- [x] T006 Create src/__init__.py (empty module init)
- [x] T007 [P] Create src/config.py with environment configuration loading (LLM_API_KEY, LLM_API_BASE, LLM_MODEL, CACHE_DIR, MAX_FILE_SIZE_MB)
- [x] T008 [P] Create src/models/__init__.py
- [x] T009 [P] Create src/models/question.py with Pydantic models: Options, Evidence, Question (matching contracts/question-schema.json)
- [x] T010 [P] Create src/models/lecture.py with Pydantic models: Slide, Lecture, FileType enum
- [x] T011 [P] Create src/models/quiz.py with Pydantic model: QuizSession, DifficultyLevel enum
- [x] T012 [P] Create src/utils/__init__.py
- [x] T013 [P] Create src/utils/file_utils.py with file validation (size check, extension check)
- [x] T014 [P] Create src/utils/hash_utils.py with SHA-256 file hashing function

**Checkpoint**: Foundation ready ✅

---

## Phase 3: User Story 1 - Upload and Generate Quiz (Priority: P1) 🎯 MVP ✅

**Goal**: User can upload PDF/PPTX files and generate MCQ questions

**Independent Test**: Upload a sample PDF, generate questions, verify questions have correct structure

### Tests for User Story 1 ✅

- [x] T015 [P] [US1] Create tests/test_extractors/__init__.py
- [x] T016 [P] [US1] Create test for PDF extraction in tests/test_extractors/test_pdf_extractor.py
- [x] T017 [P] [US1] Create test for PPTX extraction in tests/test_extractors/test_pptx_extractor.py
- [x] T018 [P] [US1] Create tests/test_generators/__init__.py
- [x] T019 [P] [US1] Create test for question generation in tests/test_generators/test_question_generator.py
- [x] T020 [P] [US1] Create tests/test_models/__init__.py
- [x] T021 [P] [US1] Create test for question model validation in tests/test_models/test_question.py

### Implementation for User Story 1 ✅

- [x] T022 [P] [US1] Create src/extractors/__init__.py
- [x] T023 [P] [US1] Create src/extractors/base.py with abstract Extractor base class (extract method signature)
- [x] T024 [US1] Create src/extractors/pdf_extractor.py with PDFExtractor class using PyMuPDF
- [x] T025 [US1] Create src/extractors/pptx_extractor.py with PPTXExtractor class using python-pptx
- [x] T026 [P] [US1] Create src/generators/__init__.py
- [x] T027 [P] [US1] Create src/generators/prompts.py with LLM prompt templates for question generation
- [x] T028 [US1] Create src/generators/llm_client.py with OpenAI-compatible LLM client (API key from config)
- [x] T029 [US1] Create src/generators/question_generator.py with QuestionGenerator class
- [x] T030 [P] [US1] Create src/ui/__init__.py
- [x] T031 [US1] Create src/ui/components.py with file uploader component, quiz configuration form
- [x] T032 [US1] Create src/app.py with Streamlit main page: file upload, configuration, generate button

**Checkpoint**: User Story 1 complete ✅

---

## Phase 4: User Story 2 - Take Quiz with Instant Feedback (Priority: P1) ✅

**Goal**: User can answer questions and see instant Correct/Incorrect feedback with evidence

**Independent Test**: Answer a question, verify feedback appears within 500ms with correct evidence display

### Implementation for User Story 2 ✅

- [x] T033 [P] [US2] Create src/ui/quiz_display.py with question display component (question text, options A-D)
- [x] T034 [P] [US2] Create src/ui/feedback.py with feedback component (Correct/Incorrect styling, evidence display)
- [x] T035 [US2] Update src/app.py to integrate quiz display and feedback
- [x] T036 [US2] Add session state management for tracking answers and score in src/app.py
- [x] T037 [US2] Add evidence display with lecture name, slide number, excerpt in src/ui/feedback.py

**Checkpoint**: User Story 2 complete ✅

---

## Phase 5: User Story 3 - View Explanation (Priority: P2) ✅

**Goal**: User can click "?" button to see explanation of question and correct answer

**Independent Test**: Click "?" button on a question, verify explanation panel opens with LLM-generated content

### Implementation for User Story 3 ✅

- [x] T038 [P] [US3] Create explanation generation in src/generators/question_generator.py
- [x] T039 [US3] Add "?" button component to src/ui/feedback.py with expand/collapse behavior
- [x] T040 [US3] Update src/app.py to handle explanation requests and display

**Checkpoint**: User Story 3 complete ✅

---

## Phase 6: User Story 4 - Configure Quiz Parameters (Priority: P2) ✅

**Goal**: User can configure number of questions and difficulty level

**Independent Test**: Set quiz to 10 questions with "Hard" difficulty, verify generated quiz matches configuration

### Implementation for User Story 4 ✅

- [x] T041 [US4] Enhance src/ui/components.py with number of questions dropdown (5, 10, 15, 20)
- [x] T042 [US4] Enhance src/ui/components.py with difficulty filter (easy/medium/hard/mixed)
- [x] T043 [US4] Update src/generators/question_generator.py to respect configuration parameters
- [x] T044 [US4] Update src/app.py to pass configuration to question generator

**Checkpoint**: User Story 4 complete ✅

---

## Phase 7: User Story 5 - Cached Questions (Priority: P3) ✅

**Goal**: Previously generated questions load instantly from cache

**Independent Test**: Generate quiz, close session, return, verify cached content loads within 2 seconds

### Tests for User Story 5 ✅

- [x] T045 [P] [US5] Create tests/test_cache/__init__.py
- [x] T046 [P] [US5] Create test for question caching in tests/test_cache/test_question_cache.py

### Implementation for User Story 5 ✅

- [x] T047 [P] [US5] Create src/cache/__init__.py
- [x] T048 [US5] Create src/cache/question_cache.py with QuestionCache class (file hash key, JSON storage)
- [x] T049 [US5] Update src/generators/question_generator.py to check cache before generating
- [x] T050 [US5] Update src/app.py to save generated questions to cache
- [x] T051 [US5] Add cache invalidation logic when file hash changes

**Checkpoint**: User Story 5 complete ✅

---

## Phase 8: Polish & Cross-Cutting Concerns ✅

**Purpose**: Improvements that affect multiple user stories

- [x] T052 [P] Add error handling for LLM API failures in src/generators/llm_client.py
- [x] T053 [P] Add error handling for file extraction failures in src/extractors/
- [x] T054 [P] Add loading spinners during quiz generation in src/app.py
- [x] T055 [P] Add validation for maximum file size (50MB) in src/ui/components.py
- [x] T056 [P] Add user-friendly error messages for common issues (API key missing, file too large, no text extracted)
- [x] T057 [P] Add CSS styling for quiz UI (difficulty badges, feedback colors) in src/app.py
- [x] T058 Create tests/conftest.py with pytest fixtures (mock LLM client, sample files)
- [x] T059 Run full test suite and fix any failures
- [x] T060 Update README.md with complete usage instructions
- [x] T061 Run quickstart.md validation to ensure setup instructions work

---

## Summary ✅ COMPLETE

| Metric | Value |
|--------|-------|
| **Total Tasks** | 61 |
| **Completed Tasks** | 61 ✅ |
| **Setup Tasks** | 5/5 |
| **Foundational Tasks** | 9/9 |
| **User Story 1 Tasks** | 18/18 |
| **User Story 2 Tasks** | 5/5 |
| **User Story 3 Tasks** | 3/3 |
| **User Story 4 Tasks** | 4/4 |
| **User Story 5 Tasks** | 7/7 |
| **Polish Tasks** | 10/10 |

---

## Implementation Complete! 🎉

All user stories have been implemented:
- ✅ US1: Upload and generate quiz from PDF/PPTX
- ✅ US2: Take quiz with instant feedback and evidence
- ✅ US3: View explanations via "?" button
- ✅ US4: Configure quiz parameters
- ✅ US5: Caching for faster repeated access

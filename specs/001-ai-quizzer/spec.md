# Feature Specification: AI Quizzer - Dynamic MCQ Generator

**Feature Branch**: `001-ai-quizzer`  
**Created**: 2026-01-14  
**Status**: Draft  
**Input**: User description: "Build a Streamlit web app that generates dynamic English MCQ quizzes from lecture materials (PDF/PPTX)"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Upload Lecture Materials and Generate Quiz (Priority: P1)

As a student, I want to upload my lecture materials (PDF or PPTX files) and generate a dynamic MCQ quiz so that I can test my understanding of the material.

**Why this priority**: This is the core functionality - without file upload and quiz generation, the app has no value. This enables the fundamental use case.

**Independent Test**: Can be fully tested by uploading a sample PDF/PPTX file, selecting difficulty level, and receiving generated questions. Delivers immediate value as a quiz generation tool.

**Acceptance Scenarios**:

1. **Given** a user is on the home page, **When** they upload a valid PDF file containing lecture content, **Then** the system accepts the file and displays a success message
2. **Given** a user has uploaded a lecture file, **When** they select difficulty level (easy/medium/hard) and click "Generate Quiz", **Then** the system generates MCQ questions within 30 seconds
3. **Given** a user uploads multiple files, **When** they generate a quiz, **Then** questions are generated from all uploaded lecture content
4. **Given** a user uploads an unsupported file format (e.g., .doc, .txt), **When** they try to upload, **Then** the system shows a clear error message indicating only PDF and PPTX are supported

---

### User Story 2 - Take Quiz with Instant Feedback (Priority: P1)

As a student taking a quiz, I want to see instant feedback when I select an answer so that I know immediately whether I understood the concept correctly.

**Why this priority**: Instant feedback is critical for learning. This is essential for the core user experience and must be available from MVP.

**Independent Test**: Can be tested by answering any generated question and observing immediate correct/incorrect feedback with visual indicators.

**Acceptance Scenarios**:

1. **Given** a generated quiz is displayed, **When** the user selects an answer option (A, B, C, or D), **Then** feedback ("Correct!" or "Incorrect") appears instantly (within 500ms)
2. **Given** the user selects the correct answer, **When** feedback is shown, **Then** the feedback is visually positive (green coloring/checkmark)
3. **Given** the user selects an incorrect answer, **When** feedback is shown, **Then** the correct answer is highlighted along with the incorrect feedback
4. **Given** feedback is shown, **When** the user views the result, **Then** evidence from the lecture (lecture name, slide/page number, exact excerpt) is displayed

---

### User Story 3 - View Explanation for Questions (Priority: P2)

As a student who wants to understand a question deeper, I want to click a "?" button to see an explanation of the question and why the correct answer is correct, so I can learn from my mistakes.

**Why this priority**: Explanations enhance learning but aren't strictly required for basic quiz functionality. This adds significant educational value after core features work.

**Independent Test**: Can be tested by clicking the "?" button on any question and receiving an LLM-generated explanation.

**Acceptance Scenarios**:

1. **Given** a question is displayed, **When** the user clicks the "?" button, **Then** an explanation panel expands showing why the correct answer is correct
2. **Given** the explanation is shown, **When** the user reads it, **Then** the explanation references the source material and explains the reasoning
3. **Given** explanation has been shown, **When** user clicks "?" again, **Then** the explanation panel collapses

---

### User Story 4 - Configure Quiz Parameters (Priority: P2)

As a student preparing for an exam, I want to configure the number of questions and mix of difficulty levels so that I can create a quiz that matches my study needs.

**Why this priority**: Configuration enhances usability but basic default settings allow core functionality. Adds flexibility after MVP.

**Independent Test**: Can be tested by adjusting quiz parameters and verifying generated quiz matches the selections.

**Acceptance Scenarios**:

1. **Given** the user is on the quiz configuration screen, **When** they select number of questions (e.g., 5, 10, 20), **Then** the generated quiz contains that many questions
2. **Given** the user selects "Mix" for difficulty, **When** quiz is generated, **Then** the quiz contains a balanced mix of easy, medium, and hard questions
3. **Given** the user selects "Hard only" difficulty, **When** quiz is generated, **Then** all questions are hard difficulty level

---

### User Story 5 - Benefit from Cached Questions (Priority: P3)

As a returning user, I want previously generated questions to load instantly from cache so that I don't waste time and API costs waiting for regeneration.

**Why this priority**: Caching is an optimization. The app works without it but becomes more efficient with it.

**Independent Test**: Can be tested by generating a quiz, closing the session, returning, and observing faster load times for the same content.

**Acceptance Scenarios**:

1. **Given** a quiz has been previously generated for a specific file, **When** the user uploads the same unchanged file, **Then** cached questions load within 2 seconds
2. **Given** the source file has been modified, **When** the user uploads it, **Then** the cache is invalidated and new questions are generated
3. **Given** the user selects different difficulty settings for cached content, **When** they generate, **Then** appropriate questions are served from cache or generated as needed

---

### Edge Cases

- What happens when a PDF has no extractable text (scanned images only)? → Display error: "Cannot extract text from this PDF. Please ensure the document contains selectable text."
- What happens when PPTX slides are empty or contain only images? → Skip empty slides and warn user about slides with no text content
- What happens when LLM API is unavailable or rate-limited? → Display user-friendly error with retry option
- What happens when .env file is missing or API key is invalid? → Display setup instructions prompting user to configure the .env file
- What happens when file is too large (>50MB)? → Reject upload with clear file size limit message
- What happens when LLM returns malformed JSON? → Retry up to 3 times, then show error asking user to try again

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST accept PDF files and treat each page as a "slide" for content extraction
- **FR-002**: System MUST accept PPTX files and extract text from actual slides
- **FR-003**: System MUST generate MCQ questions with exactly 4 options (A, B, C, D)
- **FR-004**: System MUST categorize each question as easy, medium, or hard difficulty
- **FR-005**: System MUST provide instant visual feedback (Correct/Incorrect) when user selects an answer
- **FR-006**: System MUST display evidence for each question: lecture name, slide/page number, exact text excerpt
- **FR-007**: System MUST provide a "?" button on each question that shows LLM-generated explanation
- **FR-008**: System MUST load LLM API credentials from environment variables (never hardcoded)
- **FR-009**: System MUST validate LLM output against a strict JSON schema before displaying
- **FR-010**: System MUST cache generated questions to avoid regenerating for unchanged content
- **FR-011**: System MUST invalidate cache when source files are modified (based on file hash)
- **FR-012**: System MUST allow users to configure number of questions (5, 10, 20 options)
- **FR-013**: System MUST allow users to select difficulty filter (easy/medium/hard/mixed)

### Key Entities

- **Lecture**: Represents an uploaded document with attributes: filename, file_type (PDF/PPTX), file_hash, upload_timestamp
- **Slide/Page**: Content unit within a lecture with attributes: number (1-indexed), text_content, lecture_reference
- **Question**: Generated MCQ with attributes: question_text, options (A-D), correct_answer, difficulty, evidence
- **Evidence**: Source reference with attributes: lecture_name, slide_number, excerpt_text
- **QuizSession**: A user's quiz attempt with attributes: questions_list, answers_given, score, timestamp

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can upload a lecture file and receive generated questions within 30 seconds
- **SC-002**: 100% of displayed questions show evidence (lecture name, slide number, excerpt)
- **SC-003**: Answer feedback appears within 500ms of user selection
- **SC-004**: Cached content loads within 2 seconds (vs 30s for fresh generation)
- **SC-005**: 95% of generated questions are valid multiple choice with exactly 4 distinct options
- **SC-006**: System operates successfully with all LLM API credentials stored in environment variables only
- **SC-007**: Explanation feature ("?" button) provides relevant, understandable content for 90%+ of questions

## Assumptions

- Users have a valid LLM API key and will configure it in the `.env` file
- Uploaded documents contain selectable/extractable text (not scanned images)
- English language content only (question generation in English)
- Single user mode (no authentication or multi-user management required for MVP)
- Local file storage acceptable for caching (no cloud persistence required)

# Data Model: AI Quizzer

**Feature**: 001-ai-quizzer
**Date**: 2026-01-14

## Core Entities

### 1. Lecture

Represents an uploaded document containing lecture content.

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| id | string | Unique identifier (UUID) | Auto-generated |
| filename | string | Original file name | Required, non-empty |
| file_type | enum | PDF or PPTX | Required, {PDF, PPTX} |
| file_hash | string | SHA-256 hash of file content | Auto-calculated |
| upload_timestamp | datetime | When file was uploaded | Auto-set |
| total_pages | integer | Number of pages/slides | Calculated on extraction |

**Relationships**: Contains 1..N Slides

---

### 2. Slide

Represents a single page (PDF) or slide (PPTX) within a lecture.

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| id | string | Unique identifier | Auto-generated |
| lecture_id | string | Reference to parent Lecture | Required |
| number | integer | Page/slide number (1-indexed) | Required, >= 1 |
| text_content | string | Extracted text content | May be empty |
| has_content | boolean | Whether slide has extractable text | Calculated |

**Relationships**: Belongs to 1 Lecture, Referenced by 0..N Questions

---

### 3. Question

Generated MCQ question with evidence.

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| id | string | Unique identifier | Auto-generated |
| question_text | string | The question being asked | Required, non-empty |
| options | Options | Answer choices A-D | Required, all non-empty |
| correct_answer | enum | Correct option letter | Required, {A, B, C, D} |
| difficulty | enum | Question difficulty level | Required, {easy, medium, hard} |
| evidence | Evidence | Source reference | Required |
| explanation | string | Optional explanation text | Generated on demand |

**Relationships**: References 1 Evidence (embedded)

---

### 4. Options

Answer options for a question (embedded in Question).

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| A | string | Option A text | Required, non-empty |
| B | string | Option B text | Required, non-empty |
| C | string | Option C text | Required, non-empty |
| D | string | Option D text | Required, non-empty |

**Validation Rules**:
- All four options must be distinct
- No duplicate answer text allowed

---

### 5. Evidence

Source reference for a question (embedded in Question).

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| lecture_name | string | Original filename of lecture | Required |
| slide_number | integer | Page/slide number (1-indexed) | Required, >= 1 |
| excerpt | string | Relevant text excerpt | Required, max 500 chars |

---

### 6. QuizSession

A user's quiz attempt.

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| id | string | Session identifier | Auto-generated |
| questions | list[Question] | Questions in this quiz | Required, non-empty |
| question_count | integer | Total questions | Calculated |
| difficulty_mix | string | Difficulty setting | recorded |
| current_index | integer | Current question position | 0-based |
| answers | dict | User answers {question_id: answer} | Accumulated |
| score | integer | Correct answers count | Calculated |
| started_at | datetime | Session start time | Auto-set |
| completed_at | datetime | Session end time | Set on completion |

---

## Enum Definitions

### DifficultyLevel
```
enum DifficultyLevel:
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
```

### FileType
```
enum FileType:
    PDF = "pdf"
    PPTX = "pptx"
```

### AnswerChoice
```
enum AnswerChoice:
    A = "A"
    B = "B"
    C = "C"
    D = "D"
```

---

## Entity Relationships Diagram

```
┌─────────────┐       1..N       ┌─────────────┐
│   Lecture   │─────────────────▶│    Slide    │
└─────────────┘                  └─────────────┘
       │                               │
       │ file_hash                     │ text used for
       ▼                               ▼
┌─────────────┐       1..N       ┌─────────────┐
│    Cache    │◀─────────────────│  Question   │
└─────────────┘                  └─────────────┘
                                       │
                                       │ contains
                                       ▼
                                 ┌─────────────┐
                                 │  Evidence   │
                                 └─────────────┘
                                       │
┌─────────────┐      contains          │
│ QuizSession │───────────────────────▶│
└─────────────┘      1..N Questions
```

---

## State Transitions

### QuizSession States

```
[CREATED] ──(start)──▶ [IN_PROGRESS] ──(complete)──▶ [COMPLETED]
     │                       │
     │                       │ answer question
     │                       ▼
     │                 [IN_PROGRESS]
     │                       │
     └──(abandon)────────────┴───────────▶ [ABANDONED]
```

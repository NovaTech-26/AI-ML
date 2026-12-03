# Skillora AI Module

Cloud AI integration module for Skillora Cloud AI career platform.

## Overview

The Skillora AI module provides deterministic Python-based career development services:
- Resume information extraction
- Job description analysis
- Skill matching (deterministic, no LLM calls)
- Career readiness scoring
- Learning roadmap generation
- Interview question generation and answer evaluation

All AI interactions use cloud providers only (Google Gemini, Groq, OpenRouter). No Ollama or local LLM is used.

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd AI-ML

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env
# Edit .env with your API keys

# Verify installation
python3 -c "from ai import extract_resume_information; print('Import OK')"
```

## API Configuration

Edit `.env` with your cloud AI provider credentials:

```
AI_PROVIDER=gemini          # or groq or openrouter
GEMINI_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
OPENROUTER_API_KEY=your_key_here
```

## Public Functions

All functions are synchronous and importable independently:

```python
from ai import (
    extract_resume_information,
    analyze_job_description,
    match_resume_to_job,
    calculate_career_readiness,
    generate_learning_roadmap,
    generate_interview_questions,
    evaluate_interview_answer
)
```

### `extract_resume_information(resume_text: str) -> ResumeExtractionResponse`
Extract structured information from raw resume text.

### `analyze_job_description(job_text: str) -> JobAnalysisResponse`
Analyze job description and extract requirements.

### `match_resume_to_job(resume_data, job_data) -> SkillMatchResponse`
Match candidate skills to job requirements. Deterministic, evidence-based.

### `calculate_career_readiness(resume_data, job_data, match_data) -> CareerScoreResponse`
Calculate deterministic 0-100 career readiness score with component breakdown.

### `generate_learning_roadmap(match_data, job_data) -> LearningRoadmapResponse`
Generate step-by-step learning roadmap for missing/partial skills.

### `generate_interview_questions(job_data) -> InterviewQuestionsResponse`
Generate job-specific interview questions.

### `evaluate_interview_answer(question, answer, expected_points, job_title) -> InterviewEvaluationResponse`
Evaluate candidate answer with estimated score and feedback.

## Dependencies

Cloud AI Providers:
- **Google Gemini** (default): `google-genai` package
- **Groq**: `groq` package
- **OpenRouter**: `httpx` package for REST API

Core:
- `pydantic>=2.14` for schema validation
- `pydantic-settings>=2.5` for environment configuration
- `python-dotenv>=1.0` for `.env` file loading

Development:
- `pytest>=8.3` for testing
- `pytest-asyncio>=0.23` for async tests

## Architecture

- **Cloud AI Providers only**: Gemini, Groq, OpenRouter. No local LLM, no Ollama.
- **Deterministic Python**: Skill matching, career scoring, and roadmap generation are pure Python algorithms.
- **Evidence-based**: Skills without extracted evidence are treated as gaps (prevents false positives).
- **Backward compatible**: Days 1-6 implementations preserved.

## Supported Provider Overrides

All services accept optional `provider_override` parameter:
- `provider_override="gemini"` (default)
- `provider_override="groq"`
- `provider_override="openrouter"`

## Testing

```bash
# Run all unit tests
python3 -m pytest ai/tests/ -q

# Run integration demo
python3 ai/integration_demo.py
```

## Roadmap

- Day 1: Resume Analysis
- Day 2: Resume Extraction
- Day 3: Job Description Analysis
- Day 4: Skill Matching (Deterministic)
- Day 5: Career Readiness Scoring
- Day 6: Learning Roadmap + Interview Practice
- Day 7: Integration & Handover
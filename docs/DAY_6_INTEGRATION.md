# Day 6 Integration: Learning Roadmap & Interview Practice

## Overview
Day 6 adds two advanced AI-powered career development services to Skillora:
1. **Learning Roadmap Generator** (`generate_learning_roadmap`): Creates structured, step-by-step learning plans with verified resources, estimated hours, and prerequisites for missing or partially matched skills.
2. **Interview Practice Service** (`generate_interview_questions` & `evaluate_interview_answer`): Generates job-specific interview questions across technical, behavioral, and situational categories with expected answer points, and provides constructive evaluations with estimated scores, strengths, missing concepts, and actionable suggestions.

## Function Signatures

### Learning Roadmap
```python
from ai.services.roadmap_generator import generate_learning_roadmap
from ai.schemas.day6_schemas import LearningRoadmapRequest, LearningRoadmapResponse

def generate_learning_roadmap(request: LearningRoadmapRequest) -> LearningRoadmapResponse:
```

### Interview Practice
```python
from ai.services.interview_service import generate_interview_questions, evaluate_interview_answer
from ai.schemas.day6_schemas import (
    InterviewQuestionsRequest, InterviewQuestionsResponse,
    InterviewEvaluationRequest, InterviewEvaluationResponse
)

def generate_interview_questions(request: InterviewQuestionsRequest) -> InterviewQuestionsResponse:
def evaluate_interview_answer(request: InterviewEvaluationRequest) -> InterviewEvaluationResponse:
```

## Input Schemas

### LearningRoadmapRequest
```python
class LearningRoadmapRequest(BaseModel):
    missing_skills: List[str]            # Missing skills from skill matching
    partially_matched_skills: List[str]   # Partially matched skills
    job_title: str                       # Target job role title
    current_skill_level: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    provider_override: Optional[str] = None
```

### InterviewQuestionsRequest
```python
class InterviewQuestionsRequest(BaseModel):
    job_title: str                       # Target job role title
    job_description: str                 # Full job description text
    candidate_skills: List[str]          # Candidate's known skills
    missing_skills: List[str]            # Identified skill gaps
    num_questions: int = 5               # Number of questions (1-15)
    categories: List[Literal["Technical", "Behavioral", "Situational"]] = ["Technical", "Behavioral", "Situational"]
    difficulty_mix: Optional[dict] = None # e.g. {"Easy": 2, "Medium": 2, "Hard": 1}
    provider_override: Optional[str] = None
```

### InterviewEvaluationRequest
```python
class InterviewEvaluationRequest(BaseModel):
    question: str                        # Question asked
    candidate_answer: str                # Candidate's answer text
    job_title: str                       # Target job role
    expected_answer_points: List[str]    # Key points expected
    category: Literal["Technical", "Behavioral", "Situational"] = "Technical"
    provider_override: Optional[str] = None
```

## Output Schemas

### LearningRoadmapResponse
```python
class LearningRoadmapResponse(BaseModel):
    job_title: str
    total_skills: int
    total_steps: int
    estimated_total_hours: float
    roadmap_steps: List[RoadmapStep]     # Ordered steps with resources
    generated_at: str                    # ISO timestamp
    disclaimer: str                      # Required disclaimer
```

### InterviewQuestionsResponse
```python
class InterviewQuestionsResponse(BaseModel):
    job_title: str
    questions: List[InterviewQuestion]   # Questions with criteria & tags
    total_questions: int
    categories_covered: List[str]
    disclaimer: str
```

### InterviewEvaluationResponse
```python
class InterviewEvaluationResponse(BaseModel):
    score: float                         # 0-100 estimated score
    feedback: str                        # Constructive feedback summary
    strengths: List[str]                 # Answer strengths
    missing_concepts: List[str]          # Expected points missed
    improvement_suggestions: List[str]   # Actionable next steps
    disclaimer: str                      # Required: "AI estimate, not an objective measure"
```

## Key Principles & Architecture
- **Cloud AI Provider Integration**: Uses `ProviderFactory` (Gemini, Groq, OpenRouter). No local LLM or Ollama.
- **Verified URLs Only**: Resource URLs are either LLM-verified or supplied via curated safe fallbacks (`CURATED_RESOURCES`). Never invents URLs.
- **Independent & Decoupled**: Services are independent of FastAPI, DB models, and file storage. Compatible with existing `Learning_roadmaps` and `Interview_practice` tables at the integration level.
- **Required Disclaimers**: Every response includes clear disclaimers regarding AI generation limitations and scoring estimates.

## Dependencies
- Python standard library (`json`, `datetime`, `typing`)
- Pydantic v2 for schema validation
- Days 1–5 provider architecture and exception classes

## Running Tests
```bash
python3 -m pytest ai/tests/test_roadmap_generator.py -v
python3 -m pytest ai/tests/test_interview_service.py -v
python3 -m pytest ai/tests/ -q
```

## Integration Demo
```bash
python3 ai/integration_demo.py
```
Demonstrates Day 6 Learning Roadmap generation and Interview Question generation + Answer evaluation using mocked cloud provider outputs.

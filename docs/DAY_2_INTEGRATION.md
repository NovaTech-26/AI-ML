# Day 2: Resume Extraction Integration Guide

## Overview
The `extract_resume_information` service provides advanced, structured extraction of resume details (skills, education, experience, projects, certifications, etc.) using Cloud AI.

## Integration

### Installation
Add to your `requirements.txt`:
```
skillora-ai @ git+https://github.com/NovaTech-26/AI-ML.git@v0.1.0
```

### Usage in Backend
Import the extraction service directly into your FastAPI application:

```python
from ai.services.resume_extractor import extract_resume_information
from ai.schemas.ai_schemas import ResumeExtractionRequest

@app.post("/api/resumes/extract")
async def extract_resume(request: ResumeExtractionRequest):
    # This service receives already-extracted plain text
    result = extract_resume_information(request.resume_text, request.provider_override)
    return result
```

### Signature
```python
def extract_resume_information(
    resume_text: str,
    provider_override: Optional[str] = None
) -> ResumeExtractionResponse:
```

### Key Capabilities
- **Structured Data:** Returns detailed objects for Work Experience, Education, Projects, Certifications.
- **Evidence-Based:** Skills include supporting text extracted from the resume.
- **Distinction:** Internships are clearly separated from full-time experience using `is_internship` flag.
- **Robust:** Handles malformed JSON and provider errors via custom `MalformedResponseError` and other exceptions.

### Example Response
```json
{
  "technical_skills": [{"skill_name": "Python", "evidence": "Python (5 years)", "category": "technical"}],
  "education": [{"degree": "B.Tech", "institution": "IIT Delhi", "graduation_year": 2018}],
  "work_experience": [
    {
      "title": "Software Engineer",
      "company": "TechCorp",
      "start_date": "2021-01",
      "end_date": "Present",
      "is_internship": false,
      "technologies": ["Python", "FastAPI"]
    }
  ],
  "internships": [],
  "missing_information": ["Phone number"]
}
```

## Testing
Run tests using:
```bash
python -m pytest ai/tests/test_resume_extractor.py -v
```
EOF

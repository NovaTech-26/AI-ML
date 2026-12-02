# Day 3 Integration: Job Description Analysis

## Overview
The Job Description Analysis service (`analyze_job_description`) extracts structured information from job descriptions, including titles, skills (required vs preferred), education, experience, responsibilities, and qualifications.

## Function Signature
```python
from ai.services.job_analyzer import analyze_job_description

def analyze_job_description(
    job_description_text: str,
    provider_override: Optional[str] = None
) -> JobAnalysisResponse:
```

## Input Format
- `job_description_text`: Plain text string.
- `provider_override` (optional): "groq", "gemini", or "openrouter".

## Pydantic Models (`ai.schemas.ai_schemas`)
- `JobAnalysisRequest`: `job_description_text`, `provider_override`
- `JobAnalysisResponse`:
    - `job_title`: Optional[str]
    - `required_technical_skills`: List[JobSkillEvidence]
    - `preferred_technical_skills`: List[JobSkillEvidence]
    - `soft_skills`: List[JobSkillEvidence]
    - `education_requirements`: List[JobEducationRequirement]
    - `experience_requirements`: List[JobExperienceRequirement]
    - `responsibilities`: List[JobResponsibility]
    - `tools_technologies`: List[JobSkillEvidence]
    - `important_qualifications`: List[JobQualification]
    - `missing_information`: List[str]
    - `analysis_notes`: Optional[str]

## Sample Input JSON (`ai/examples/job_description_sample.json`)
```json
{
  "input_job_description": "Senior Software Engineer - Backend...",
  "output_analysis": { ... }
}
```

## Integration in Main Backend
```python
from ai.services.job_analyzer import analyze_job_description

# Example usage:
try:
    analysis = analyze_job_description(job_description_text)
    print(analysis.job_title)
    for skill in analysis.required_technical_skills:
        print(f"Required: {skill.skill_name}")
except Exception as e:
    print(f"Error: {e}")
```

## Error Handling
- `ValueError`: Raised for empty input.
- `MalformedResponseError`: Raised if AI response parsing fails.
- Other standard provider exceptions (e.g., `AuthenticationError`).

## Running Tests
Run all tests including Day 3:
```bash
pytest ai/tests/
```

## Integration Demo
Run integration demo:
```bash
python ai/integration_demo.py
```

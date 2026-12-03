# Day 5 Integration: Explainable Career Readiness Scoring

## Overview
The Career Readiness Scoring service (`calculate_career_readiness`) produces a deterministic, explainable 0–100 score using the structured outputs from Day 2 (resume extraction), Day 3 (job analysis), and Day 4 (skill matching). No LLM or cloud API calls are involved in the scoring calculation — the algorithm is pure Python with documented weights and rules.

## Function Signature
```python
from ai.services.career_scorer import calculate_career_readiness
from ai.schemas.ai_schemas import ResumeExtractionResponse, JobAnalysisResponse
from ai.schemas.skill_match_schemas import SkillMatchResponse
from ai.schemas.career_score_schemas import CareerScoreResponse

def calculate_career_readiness(
    resume: ResumeExtractionResponse,
    job: JobAnalysisResponse,
    skill_match: SkillMatchResponse
) -> CareerScoreResponse:
```

## Input Schemas
- **Resume**: `ResumeExtractionResponse` (from Day 2 `extract_resume_information`)
  - `technical_skills`, `tools_technologies`, `soft_skills`: List[SkillEvidence] with evidence
  - `education`: List[EducationEntry] with degree, institution, graduation_year
  - `work_experience`: List[ExperienceEntry] with dates, is_internship flag, description
  - `certifications`: List[CertificationEntry] with name, issuer, date
- **Job**: `JobAnalysisResponse` (from Day 3 `analyze_job_description`)
  - `required_technical_skills`, `preferred_technical_skills`: List[JobSkillEvidence] with `is_required`
  - `soft_skills`: List[JobSkillEvidence]
  - `education_requirements`: List[JobEducationRequirement] with `is_required`, `degree`
  - `experience_requirements`: List[JobExperienceRequirement] with `years_required`, `years_preferred`
  - `important_qualifications`: List[JobQualification] with `is_required`, `name`
- **Skill Match**: `SkillMatchResponse` (from Day 4 `match_resume_to_job`)
  - `match_score`, `skill_evaluations`, `summary`, `strengths`, `weaknesses`, `recommendations`

## Output Schema
Returns `CareerScoreResponse` (defined in `ai/schemas/career_score_schemas.py`):

```python
class CareerScoreResponse(BaseModel):
    overall_score: float          # 0-100 weighted aggregate
    technical_skill_score: float  # 0-100 from Day 4 matching
    qualification_score: float    # 0-100 education + certifications
    experience_score: float       # 0-100 years + relevance
    
    components: List[ScoreComponent]  # Explainable breakdown
    strengths: List[str]              # Candidate strengths
    weaknesses: List[str]             # Critical gaps
    improvement_suggestions: List[str] # Actionable advice
    
    disclaimer: str                   # Required: "does not guarantee employment"
    evaluation_method: str            # How score was computed
```

### ScoreComponent
```python
class ScoreComponent(BaseModel):
    name: str              # "Technical Skills" | "Experience" | "Qualifications" | "Soft Skills"
    score: float           # 0-100 component score
    weight: float          # 0.40 | 0.30 | 0.20 | 0.10
    explanation: str       # Human-readable rationale
    details: List[str]     # Supporting calculation details
```

## Scoring Algorithm (Deterministic)

### Weights (sum = 1.0)
| Component | Weight | Description |
|-----------|--------|-------------|
| Technical Skills | 40% | Day 4 skill match, required weighted 2× preferred |
| Experience | 30% | Years vs requirements + domain relevance |
| Qualifications | 20% | Education level (60%) + certifications (40%) |
| Soft Skills | 10% | Day 4 soft skill matches + resume evidence |

### Component Calculations

#### 1. Technical Skill Score (40%)
- Uses Day 4 `SkillMatchResponse.summary`
- Required skills: matched / total required
- Preferred skills: matched / total preferred
- Combined = (required_pct × 2 × required_count + preferred_pct × preferred_count) / (2 × required_count + preferred_count)
- If no requirements: 100%

#### 2. Experience Score (30%)
- Total full-time years from `work_experience` (internships excluded)
- Against `JobExperienceRequirement.years_required` / `years_preferred`
- Scoring tiers:
  - ≥ preferred years: 100%
  - ≥ required years: 85%
  - ≥ 75% of required: 60%
  - ≥ 50% of required: 40%
  - < 50%: 20%
- No explicit requirement: tiered by absolute years (5+ = 100, 3+ = 80, 1+ = 60, <1 = 30)
- +5 bonus for relevant domain experience match

#### 3. Qualification Score (20%)
- **Education (60%)**: Highest candidate degree level vs each `JobEducationRequirement`
  - Levels: PhD(5) > Master(4) > Bachelor(3) > Associate(2) > High School(1)
  - Score = % of requirements met
- **Certifications (40%)**: Candidate certifications vs `JobQualification` (fuzzy name match)
  - Score = % of qualifications matched
- Combined = education × 0.6 + certifications × 0.4

#### 4. Soft Skills Score (10%)
- From Day 4 `skill_evaluations` where category="soft"
- Score = matched / total soft skill requirements
- Fallback if job has no soft skills: 70% if resume has evidenced soft skills, else 50%

### Overall Score
```
overall = tech × 0.40 + exp × 0.30 + qual × 0.20 + soft × 0.10
```
Rounded to 1 decimal place.

## Key Principles

### Evidence-Based, Not Name-Only
- Skills without extracted evidence in resume → treated as missing (Day 4 rule)
- Missing evidence = gap, not zero — other components still contribute
- Score reflects *demonstrated* capability, not claimed keywords

### Missing Evidence vs. Confirmed Lack
- **Missing evidence**: Skill listed but no evidence extracted → "missing" status, lowers technical score
- **Confirmed lack**: Skill not in resume at all → same "missing" status
- Both treated identically in scoring; distinction visible in explanations

### No Employment Guarantee
- Required disclaimer in every response: *"This score is an automated assessment for informational purposes only and does not guarantee employment outcomes."*
- Score is a *match indicator*, not a hiring decision

### Deterministic & Repeatable
- Same inputs → identical outputs (tested)
- No randomness, no LLM calls for scoring
- All weights and thresholds are documented constants

## Dependencies
- Python standard library (`datetime`, `typing`, `math`)
- Pydantic v2 for validation
- Day 2 `ResumeExtractionResponse`
- Day 3 `JobAnalysisResponse`
- Day 4 `SkillMatchResponse`
- New `CareerScoreResponse` in `ai/schemas/career_score_schemas.py`

## Integration in Main Backend
```python
from ai.services.resume_extractor import extract_resume_information
from ai.services.job_analyzer import analyze_job_description
from ai.services.skill_matcher import match_resume_to_job
from ai.services.career_scorer import calculate_career_readiness

# 1. Extract resume (Day 2)
resume = extract_resume_information(resume_text)

# 2. Analyze job description (Day 3)
job = analyze_job_description(job_description_text)

# 3. Match skills (Day 4)
skill_match = match_resume_to_job(resume, job)

# 4. Calculate career readiness score (Day 5)
career_score = calculate_career_readiness(resume, job, skill_match)

print(f"Overall: {career_score.overall_score}/100")
print(f"Technical: {career_score.technical_skill_score}")
print(f"Experience: {career_score.experience_score}")
print(f"Qualifications: {career_score.qualification_score}")

for comp in career_score.components:
    print(f"  {comp.name}: {comp.score} (weight: {comp.weight})")
    print(f"    {comp.explanation}")
    for detail in comp.details:
        print(f"    - {detail}")

print("\nStrengths:")
for s in career_score.strengths:
    print(f"  + {s}")

print("\nWeaknesses:")
for w in career_score.weaknesses:
    print(f"  - {w}")

print("\nSuggestions:")
for s in career_score.improvement_suggestions:
    print(f"  * {s}")

print(f"\nDisclaimer: {career_score.disclaimer}")
```

## Sample JSON Response
See `ai/examples/career_score_sample.json` for a complete example with:
- Resume extraction input (6+ years experience, B.Tech, AWS cert, 5 matched skills)
- Job analysis input (5 required skills, Kubernetes missing, 5 years required)
- Skill match input (71.4% match, 5/6 required matched)
- Full scoring output with component breakdown, strengths, weaknesses, suggestions

## Limitations
1. **No LLM reasoning**: Scores are rule-based; cannot assess quality of experience beyond years/keywords
2. **Evidence-dependent**: Relies on Day 2 extraction quality; missing evidence = missing skill
3. **English-only**: Degree/certification name matching is English-centric
4. **No proficiency levels**: All matched skills weighted equally within required/preferred tiers
5. **Static weights**: Weights are fixed; not adapted per role type
6. **Single job target**: Scores against one job description at a time

## Running Tests
```bash
python3 -m pytest ai/tests/test_career_scorer.py -v
python3 -m pytest ai/tests/ -q
```

## Integration Demo
```bash
python3 ai/integration_demo.py
```
Shows Day 5 scoring using mocked Day 2 resume extraction, Day 3 job analysis, and Day 4 skill matching outputs.
# Day 4 Integration: Resume and Job Skill Matching

## Overview
The Skill Matching service (`match_resume_to_job`) performs deterministic, evidence-based skill matching between a candidate's resume analysis (Day 2 output) and a job description analysis (Day 3 output). No LLM or cloud API calls are required — matching uses conservative Python logic with a curated synonym dictionary.

## Function Signature
```python
from ai.services.skill_matcher import match_resume_to_job
from ai.schemas.ai_schemas import ResumeExtractionResponse, JobAnalysisResponse
from ai.schemas.skill_match_schemas import SkillMatchResponse

def match_resume_to_job(
    resume: ResumeExtractionResponse,
    job: JobAnalysisResponse,
) -> SkillMatchResponse:
```

## Input Schemas
- **Resume**: `ResumeExtractionResponse` (from Day 2 `extract_resume_information`)
  - `technical_skills`: List[SkillEvidence] — technical skills with evidence
  - `tools_technologies`: List[SkillEvidence] — tools/technologies with evidence
  - `soft_skills`: List[SkillEvidence] — soft skills with evidence

- **Job**: `JobAnalysisResponse` (from Day 3 `analyze_job_description`)
  - `required_technical_skills`: List[JobSkillEvidence] — required skills with evidence and `is_required=True`
  - `preferred_technical_skills`: List[JobSkillEvidence] — preferred skills with `is_required=False`
  - `soft_skills`: List[JobSkillEvidence] — soft skills from job description
  - `tools_technologies`: List[JobSkillEvidence] — required tools/technologies
  - Each `JobSkillEvidence` has: `skill_name`, `evidence`, `is_required`, `category`

## Output Schema
Returns `SkillMatchResponse` (defined in `ai/schemas/skill_match_schemas.py`):

```python
class SkillMatchResponse(BaseModel):
    match_score: float          # 0–100 percentage
    skill_evaluations: List[SkillMatchItem]  # Per-skill details
    summary: SkillMatchSummary   # Aggregate counts
    strengths: List[str]         # Matched required skills
    weaknesses: List[str]        # Missing required skills
    recommendations: List[str]   # Actionable advice
```

### SkillMatchItem
```python
class SkillMatchItem(BaseModel):
    skill_name: str              # From job description
    status: str                  # "matched" | "missing" | "partial"
    priority: str                # "high" | "medium" | "low"
    evidence: Optional[str]      # Resume evidence if matched/partial
    explanation: str             # Human-readable rationale
    is_required: bool            # From job description
    category: str                # "technical" | "soft" | "tool" | "technology"
```

### SkillMatchSummary
```python
class SkillMatchSummary(BaseModel):
    total_job_skills: int
    matched_skills: int
    partially_matched_skills: int
    missing_skills: int
    required_skills_matched: int
    required_skills_missing: int
    preferred_skills_matched: int
    preferred_skills_missing: int
```

## Dependencies
- Python standard library (`re`, `typing`)
- Pydantic v2 for schema validation
- Day 2 `ResumeExtractionResponse` schema
- Day 3 `JobAnalysisResponse` schema
- New `SkillMatchResponse` schemas in `ai/schemas/skill_match_schemas.py`

## Matching and Synonym Rules

### Normalization
- Skill names are trimmed, whitespace-collapsed, and **lowercased**.
- **Technical distinctions preserved**: `c`, `c++`, `c#`, `java`, `javascript`, `.net`, `node.js`, `react`, `reactnative` remain distinct because their normalized forms differ.
- No unsafe substring matching or stripping of meaningful symbols (`+`, `#`, `.`, `-`).

### Synonym Dictionary (`SYNONYM_MAP`)
Only genuinely equivalent names are mapped (conservative, explicit):
| Canonical | Aliases |
|-----------|---------|
| postgresql | postgres, pgsql |
| mysql | my sql |
| sqlite | sqlite |
| django | django |
| fastapi | fastapi |
| flask | flask |
| spring | spring |
| express | express |
| python | python |
| javascript | javascript |
| typescript | typescript |
| java | java |
| c | c |
| c++ | c++ |
| c# | c# |
| go | go |
| rust | rust |
| aws | amazon web services, aws |
| docker | docker |
| kubernetes | kubernetes |
| git | git |

**Rules:**
- No mapping between related but distinct technologies (e.g., Java ≠ JavaScript, C ≠ C++, React ≠ React Native).
- A skill can match via canonical→alias or alias→canonical.
- Unknown skills match only on exact normalized name.

### Status Logic (Deterministic)
For each job skill requirement:
1. **missing** — No resume skill found by name or synonym.
2. **matched** — Resume skill found **and** has supporting evidence text.
3. **partial** — *Reserved for future use with richer evidence analysis.* Currently returns "missing" when evidence is absent to avoid false positives.

**Critical Rule**: A skill name in the resume **without** supporting evidence **never** produces "matched" status. This prevents hallucinated matches.

### Priority Rules
| Job Classification | Priority |
|--------------------|----------|
| `is_required=True` (required) | high |
| `is_required=False` (preferred) | medium |

### Required/Preferred Classification
Directly uses `is_required` from the Day 3 `JobSkillEvidence` schema.
- Required skills → `priority="high"`, counted in `required_skills_*` summary fields.
- Preferred skills → `priority="medium"`, counted in `preferred_skills_*` summary fields.

## Integration in Main Backend
```python
from ai.services.resume_extractor import extract_resume_information
from ai.services.job_analyzer import analyze_job_description
from ai.services.skill_matcher import match_resume_to_job

# 1. Extract resume (Day 2)
resume = extract_resume_information(resume_text)

# 2. Analyze job description (Day 3)
job = analyze_job_description(job_description_text)

# 3. Match skills (Day 4)
match = match_resume_to_job(resume, job)

print(f"Match Score: {match.match_score}%")
print(f"Missing Required: {match.summary.required_skills_missing}")
for weakness in match.weaknesses:
    print(f"  - {weakness}")
for rec in match.recommendations:
    print(f"  - {rec}")
```

## Sample JSON Response
See `ai/examples/skill_match_sample.json` for a complete example with:
- Resume extraction input (Python, FastAPI, Docker, Git, PostgreSQL, AWS, Communication)
- Job analysis input (Python, FastAPI, Docker, Kubernetes[req], GraphQL[pref], Communication, Git)
- Full matching output with evaluations, summary, strengths, weaknesses, recommendations

## Limitations
1. **No LLM reasoning**: Matching is exact-name or curated-synonym only. Does not infer related skills (e.g., "Django" does not partially match "FastAPI").
2. **Evidence-only matching**: A skill listed on the resume without extracted evidence is treated as missing. This is conservative but prevents false positives.
3. **No fuzzy/approximate matching**: Typos or variations outside `SYNONYM_MAP` are not matched.
4. **Single-language**: English-only skill names in current synonym dictionary.
5. **No weighting by proficiency level**: All matched skills contribute equally to match_score.
6. **Partial status reserved**: Currently returns "missing" for skills without evidence; future versions may use "partial" for skills with related but incomplete evidence.

## Running Tests
```bash
python3 -m pytest ai/tests/test_skill_matcher.py -v
python3 -m pytest ai/tests/ -q
```

## Integration Demo
```bash
python3 ai/integration_demo.py
```
Shows Day 4 matching using mocked Day 2 resume extraction and Day 3 job analysis outputs.
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class ResumeAnalysisRequest(BaseModel):
    resume_text: str = Field(..., description="Extracted plain text of candidate resume")
    provider_override: Optional[str] = Field(None, description="Optional provider override (groq, gemini, openrouter)")

class ResumeAnalysisResponse(BaseModel):
    candidate_profile: str
    professional_summary: str
    technical_skills: List[str]
    soft_skills: List[str]
    education: List[str]
    work_experience: List[str]
    internships: List[str]
    projects: List[str]
    certifications: List[str]
    achievements: List[str]
    missing_or_unclear_information: List[str]
    evidence_based_observations: List[str]
    raw_analysis_text: str

class JobAnalysisRequest(BaseModel):
    job_description: str = Field(..., description="Job description text")
    job_title: str = Field(..., description="Title of the job role")
    provider_override: Optional[str] = Field(None, description="Optional provider override")

class JobAnalysisResponse(BaseModel):
    job_title: str
    company_summary: Optional[str] = None
    extracted_required_skills: List[str]
    experience_level: str
    key_responsibilities: List[str]

class SkillMatchingRequest(BaseModel):
    candidate_skills: List[str]
    required_skills: List[str]
    provider_override: Optional[str] = Field(None, description="Optional provider override")

class SkillGapItem(BaseModel):
    skill_name: str
    status: str = Field(..., description="'matched', 'missing', or 'partial'")
    priority: str = Field(..., description="'high', 'medium', or 'low'")

class SkillMatchingResponse(BaseModel):
    match_score: float = Field(..., description="Match score percentage from 0 to 100")
    strengths: List[str]
    weaknesses: List[str]
    skill_gaps: List[SkillGapItem]

class CareerReadinessRequest(BaseModel):
    resume_text: str
    job_description: str
    job_title: str
    provider_override: Optional[str] = None

class CareerReadinessResponse(BaseModel):
    readiness_score: float = Field(..., description="Readiness score from 0 to 100")
    overall_assessment: str
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    skill_gaps: List[SkillGapItem]

class LearningRoadmapRequest(BaseModel):
    missing_skills: List[str]
    job_title: str
    provider_override: Optional[str] = None

class RoadmapStep(BaseModel):
    skill_name: str
    step_order: int
    resource: str
    status: str = "pending"

class LearningRoadmapResponse(BaseModel):
    job_title: str
    roadmap_steps: List[RoadmapStep]

class InterviewQuestionsRequest(BaseModel):
    job_title: str
    job_description: str
    candidate_skills: List[str]
    num_questions: int = Field(5, description="Number of interview questions to generate")
    provider_override: Optional[str] = None

class InterviewQuestionItem(BaseModel):
    question_id: int
    question: str
    category: str = Field(..., description="Technical, Behavioral, or Situational")
    evaluation_criteria: List[str]

class InterviewQuestionsResponse(BaseModel):
    questions: List[InterviewQuestionItem]

class InterviewEvaluationRequest(BaseModel):
    question: str
    candidate_answer: str
    job_title: str
    provider_override: Optional[str] = None

class InterviewEvaluationResponse(BaseModel):
    score: float = Field(..., description="Score from 0 to 100")
    feedback: str
    strengths: List[str]
    improvements: List[str]


# ===== Resume Extraction Schemas (Day 2) =====

class SkillEvidence(BaseModel):
    """A skill with supporting evidence from the resume."""
    skill_name: str = Field(..., description="Name of the skill")
    evidence: Optional[str] = Field(None, description="Supporting text from resume")
    category: str = Field(default="technical", description="Category: 'technical', 'soft', 'tool', 'technology'")


class EducationEntry(BaseModel):
    """Educational qualification entry."""
    degree: str = Field(..., description="Degree name (e.g., 'B.Tech in Computer Science')")
    institution: Optional[str] = Field(None, description="Institution name")
    graduation_year: Optional[int] = Field(None, description="Year of graduation")
    details: Optional[str] = Field(None, description="Additional details (honors, GPA, etc.)")


class ExperienceEntry(BaseModel):
    """Work or internship experience entry."""
    title: str = Field(..., description="Job/internship title")
    company: str = Field(..., description="Company/organization name")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM or YYYY)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM, YYYY, or 'Present')")
    is_internship: bool = Field(default=False, description="True if internship, False if full-time")
    description: Optional[str] = Field(None, description="Role description and achievements")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")


class ProjectEntry(BaseModel):
    """Project entry."""
    name: str = Field(..., description="Project name")
    description: Optional[str] = Field(None, description="Project description")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")
    role: Optional[str] = Field(None, description="Candidate's role in project")
    link: Optional[str] = Field(None, description="Project URL (GitHub, live demo, etc.)")


class CertificationEntry(BaseModel):
    """Certification entry."""
    name: str = Field(..., description="Certification name")
    issuer: Optional[str] = Field(None, description="Issuing organization")
    date_obtained: Optional[str] = Field(None, description="Date obtained (YYYY-MM or YYYY)")
    expiry_date: Optional[str] = Field(None, description="Expiry date if applicable")
    credential_id: Optional[str] = Field(None, description="Credential ID or verification URL")


class ResumeExtractionRequest(BaseModel):
    resume_text: str = Field(..., description="Extracted plain text of candidate resume", min_length=1)
    provider_override: Optional[str] = Field(None, description="Optional provider override (groq, gemini, openrouter)")


class ResumeExtractionResponse(BaseModel):
    """Structured response for resume information extraction."""
    technical_skills: List[SkillEvidence] = Field(default_factory=list, description="Technical skills with evidence")
    soft_skills: List[SkillEvidence] = Field(default_factory=list, description="Soft skills with evidence")
    tools_technologies: List[SkillEvidence] = Field(default_factory=list, description="Tools and technologies with evidence")
    education: List[EducationEntry] = Field(default_factory=list, description="Educational qualifications")
    work_experience: List[ExperienceEntry] = Field(default_factory=list, description="Full-time work experience")
    internships: List[ExperienceEntry] = Field(default_factory=list, description="Internship experience")
    projects: List[ProjectEntry] = Field(default_factory=list, description="Projects")
    certifications: List[CertificationEntry] = Field(default_factory=list, description="Certifications")
    missing_information: List[str] = Field(default_factory=list, description="Clearly missing or unclear information")
    extraction_notes: Optional[str] = Field(None, description="Notes about extraction quality or limitations")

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

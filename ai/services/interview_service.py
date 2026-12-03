"""Interview Practice Service for Skillora Day 6.

Generates job-specific interview questions and evaluates candidate answers
using the cloud provider interface. No local LLM or Ollama.
"""

import json
from typing import List, Optional, Dict, Any

from ai.providers.factory import ProviderFactory
from ai.schemas.day6_schemas import (
    InterviewQuestionsRequest,
    InterviewQuestionsResponse,
    InterviewQuestion,
    InterviewEvaluationRequest,
    InterviewEvaluationResponse,
)
from ai.exceptions import MalformedResponseError


def _build_interview_questions_prompt(request: InterviewQuestionsRequest) -> str:
    """Build the prompt for interview question generation."""
    categories_str = ", ".join(request.categories)
    difficulty_info = ""
    if request.difficulty_mix:
        diff_items = [f"{k}: {v}" for k, v in request.difficulty_mix.items()]
        difficulty_info = f"Difficulty distribution: {', '.join(diff_items)}. "

    candidate_skills_str = ", ".join(request.candidate_skills) if request.candidate_skills else "Not specified"
    missing_skills_str = ", ".join(request.missing_skills) if request.missing_skills else "Not specified"

    return f"""
Generate {request.num_questions} interview questions for the job role: '{request.job_title}'.

Job Description:
{request.job_description}

Candidate Profile:
- Known skills: {candidate_skills_str}
- Identified skill gaps: {missing_skills_str}

Requirements:
- Categories to cover: {categories_str}
- {difficulty_info}
- Questions should be specific to the job description and candidate's skill gaps
- Each question must include expected_answer_points (key concepts a strong answer should cover)
- Include skill_tags indicating which skills the question tests
- Include follow_up_hints for deeper exploration
- Mix of question types appropriate for the role

Return valid JSON with exactly this structure:
{{
  "questions": [
    {{
      "question_id": 1,
      "question": "Describe how you would design a scalable API rate limiter.",
      "category": "Technical",
      "difficulty": "Medium",
      "expected_answer_points": ["Token bucket algorithm", "Distributed systems considerations", "Redis implementation"],
      "skill_tags": ["System Design", "Redis", "APIs"],
      "follow_up_hints": ["How would you handle distributed rate limiting?", "What about fairness?"]
    }}
  ]
}}

Important:
- category must be one of: Technical, Behavioral, Situational
- difficulty must be one of: Easy, Medium, Hard
- question_id should be sequential starting from 1
- expected_answer_points should be specific and actionable
- If URL references needed, use generic references (e.g., "official documentation")
"""


def _build_evaluation_prompt(request: InterviewEvaluationRequest) -> str:
    """Build the prompt for interview answer evaluation."""
    expected_points_str = ""
    if request.expected_answer_points:
        expected_points_str = "\nExpected key points:\n" + "\n".join(f"- {p}" for p in request.expected_answer_points)

    return f"""
Evaluate the candidate's answer for a {request.category} interview question for the role: '{request.job_title}'.

Question:
{request.question}

Candidate Answer:
{request.candidate_answer}
{expected_points_str}

Provide a fair, constructive evaluation focusing on:
1. What the candidate covered well
2. What key concepts were missing
3. Specific improvement suggestions
4. An estimated score (0-100)

Return valid JSON with exactly this structure:
{{
  "score": 75.0,
  "feedback": "Good understanding of core concepts but missed distributed systems considerations.",
  "strengths": ["Clear explanation of token bucket", "Mentioned Redis"],
  "missing_concepts": ["Distributed rate limiting", "Fairness guarantees", "Failure handling"],
  "improvement_suggestions": [
    "Study distributed rate limiting patterns (e.g., sliding window log)",
    "Practice system design questions with scalability constraints",
    "Review Redis cluster and sentinel for high availability"
  ]
}}

Important:
- Score must be between 0 and 100
- Be specific and actionable in feedback
- missing_concepts should reference expected_answer_points where applicable
- improvement_suggestions should be concrete next steps
"""


def generate_interview_questions(request: InterviewQuestionsRequest) -> InterviewQuestionsResponse:
    """Generate job-specific interview questions using the configured cloud AI provider.

    Args:
        request: InterviewQuestionsRequest with job details, candidate profile, and preferences.

    Returns:
        InterviewQuestionsResponse with generated questions and metadata.
    """
    provider = ProviderFactory.get_provider(request.provider_override)

    system_prompt = (
        "You are Skillora Interview Question Generator. "
        "Create targeted, realistic interview questions with clear evaluation criteria. "
        "Return only valid JSON matching the exact structure requested. No markdown."
    )

    prompt = _build_interview_questions_prompt(request)

    raw_response = provider.generate_text(
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=0.3,
        response_format={"type": "json_object"}
    )

    try:
        cleaned = raw_response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        data = json.loads(cleaned.strip())
    except Exception as e:
        raise MalformedResponseError(f"Failed to parse interview questions JSON: {e}. Raw: {raw_response[:500]}")

    questions: List[InterviewQuestion] = []
    for i, q_data in enumerate(data.get("questions", [])):
        question = InterviewQuestion(
            question_id=int(q_data.get("question_id", i + 1)),
            question=q_data.get("question", "Describe your experience with this topic."),
            category=q_data.get("category", "Technical"),
            difficulty=q_data.get("difficulty", "Medium"),
            expected_answer_points=q_data.get("expected_answer_points", []),
            skill_tags=q_data.get("skill_tags", []),
            follow_up_hints=q_data.get("follow_up_hints", []),
        )
        questions.append(question)

    categories_covered = list(set(q.category for q in questions))

    return InterviewQuestionsResponse(
        job_title=request.job_title,
        questions=questions,
        total_questions=len(questions),
        categories_covered=categories_covered,
    )


def evaluate_interview_answer(request: InterviewEvaluationRequest) -> InterviewEvaluationResponse:
    """Evaluate a candidate's interview answer using the configured cloud AI provider.

    Args:
        request: InterviewEvaluationRequest with question, answer, and expected points.

    Returns:
        InterviewEvaluationResponse with AI-estimated score, feedback, and actionable suggestions.
    """
    provider = ProviderFactory.get_provider(request.provider_override)

    system_prompt = (
        "You are Skillora Interview Evaluator. "
        "Provide fair, constructive evaluations with specific feedback. "
        "Return only valid JSON matching the exact structure requested. No markdown. "
        "Always include the required disclaimer about AI scoring limitations."
    )

    prompt = _build_evaluation_prompt(request)

    raw_response = provider.generate_text(
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    try:
        cleaned = raw_response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        data = json.loads(cleaned.strip())
    except Exception as e:
        raise MalformedResponseError(f"Failed to parse interview evaluation JSON: {e}. Raw: {raw_response[:500]}")

    # Ensure score is within bounds
    score = float(data.get("score", 0.0))
    score = max(0.0, min(100.0, score))

    return InterviewEvaluationResponse(
        score=score,
        feedback=data.get("feedback", "No feedback provided."),
        strengths=data.get("strengths", []),
        missing_concepts=data.get("missing_concepts", []),
        improvement_suggestions=data.get("improvement_suggestions", []),
    )
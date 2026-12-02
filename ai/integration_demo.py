import os
import sys
import json
from unittest.mock import patch, MagicMock

# Ensure we can import AI-ML modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai.services.ai_service import AIService
from ai.services.resume_extractor import extract_resume_information
from ai.config import ai_settings

def run_integration_demo():
    print("=== Skillora Cloud AI Integration Demo (Mocked Test Mode) ===")
    print("Default Provider: Google Gemini (gemini-2.5-flash)")

    # Mock resume extraction response
    mock_extraction_response = {
        "technical_skills": [
            {"skill_name": "Python", "evidence": "Python (5 years)", "category": "technical"},
            {"skill_name": "FastAPI", "evidence": "FastAPI (3 years)", "category": "technical"},
            {"skill_name": "PostgreSQL", "evidence": "PostgreSQL (4 years)", "category": "technical"},
            {"skill_name": "Docker", "evidence": "Docker (3 years)", "category": "tool"},
            {"skill_name": "Kubernetes", "evidence": "Kubernetes (2 years)", "category": "tool"},
        ],
        "soft_skills": [
            {"skill_name": "Problem solving", "evidence": "Reduced latency by 40%", "category": "soft"},
            {"skill_name": "Team leadership", "evidence": "Led team of 5 engineers", "category": "soft"},
        ],
        "tools_technologies": [
            {"skill_name": "Git", "evidence": "Git", "category": "tool"},
            {"skill_name": "VS Code", "evidence": "VS Code", "category": "tool"},
        ],
        "education": [
            {
                "degree": "B.Tech in Computer Science",
                "institution": "Indian Institute of Technology (IIT) Delhi",
                "graduation_year": 2018,
                "details": "Relevant coursework: Data Structures, Algorithms"
            }
        ],
        "work_experience": [
            {
                "title": "Senior Software Engineer",
                "company": "TechCorp Inc.",
                "start_date": "2021-01",
                "end_date": "Present",
                "is_internship": False,
                "description": "Led team of 5 engineers building microservices platform. Reduced API latency by 40%.",
                "technologies": ["Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "AWS"]
            },
            {
                "title": "Software Engineer",
                "company": "StartupXYZ",
                "start_date": "2018-06",
                "end_date": "2020-12",
                "is_internship": False,
                "description": "Built RESTful APIs for e-commerce platform.",
                "technologies": ["Python", "Django", "PostgreSQL", "Redis", "Docker"]
            }
        ],
        "internships": [
            {
                "title": "Software Engineering Intern",
                "company": "Google",
                "start_date": "2017-06",
                "end_date": "2017-08",
                "is_internship": True,
                "description": "Built automated code review bot using Python.",
                "technologies": ["Python", "Go", "Bazel"]
            }
        ],
        "projects": [
            {
                "name": "Skillora Career Platform",
                "description": "AI-powered career readiness platform",
                "technologies": ["Python", "FastAPI", "React", "PostgreSQL", "Gemini API"],
                "role": "Creator",
                "link": "github.com/johndoe/skillora"
            }
        ],
        "certifications": [
            {
                "name": "AWS Certified Solutions Architect - Associate",
                "issuer": "Amazon Web Services",
                "date_obtained": "2022",
                "credential_id": "AWS-CSAA-12345678"
            }
        ],
        "missing_information": ["Phone number", "LinkedIn profile"],
        "extraction_notes": "All major sections extracted successfully."
    }

    # Mock skill matching response
    mock_skill_match_response = {
        "match_score": 66.7,
        "strengths": ["Python", "FastAPI"],
        "weaknesses": ["Docker", "Kubernetes"],
        "skill_gaps": [
            {"skill_name": "Docker", "status": "missing", "priority": "high"},
            {"skill_name": "Kubernetes", "status": "missing", "priority": "medium"}
        ]
    }

    # Mock resume analysis response (Day 1)
    mock_resume_response = {
        "candidate_profile": "AI Software Engineer with Python and FastAPI experience.",
        "professional_summary": "Motivated developer building scalable career platforms.",
        "technical_skills": ["Python", "FastAPI", "SQLAlchemy", "SQLite"],
        "soft_skills": ["Problem Solving", "Teamwork"],
        "education": ["B.Tech in Computer Science"],
        "work_experience": ["Software Engineer at TechCorp"],
        "internships": [],
        "projects": ["Skillora Career Readiness Platform"],
        "certifications": ["AWS Certified Developer"],
        "achievements": ["Reduced latency by 40%"],
        "missing_or_unclear_information": [],
        "evidence_based_observations": ["Demonstrated proficiency in Python and FastAPI."]
    }

    resume_text = """John Doe
Software Engineer
Email: john.doe@example.com

SUMMARY
Experienced Python developer with 5 years building scalable web applications using FastAPI, Django, and PostgreSQL.
Strong background in cloud infrastructure (AWS, Docker, Kubernetes) and CI/CD pipelines.

TECHNICAL SKILLS
Python (5 years), FastAPI (3 years), PostgreSQL (4 years), Docker (3 years), Kubernetes (2 years),
AWS (EC2, S3, Lambda), Redis, SQLAlchemy, Git, CI/CD (GitHub Actions), REST APIs, GraphQL

EDUCATION
B.Tech in Computer Science, Indian Institute of Technology (IIT) Delhi, 2018

WORK EXPERIENCE
Senior Software Engineer, TechCorp Inc. (Jan 2021 - Present)
- Led team of 5 engineers building microservices platform
- Reduced API latency by 40% through caching and query optimization
- Technologies: Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS

Software Engineer, StartupXYZ (Jun 2018 - Dec 2020)
- Built RESTful APIs for e-commerce platform
- Technologies: Python, Django, PostgreSQL, Redis, Docker

INTERNSHIPS
Software Engineering Intern, Google (Summer 2017)
- Built automated code review bot using Python
- Technologies: Python, Go, Bazel

PROJECTS
Skillora Career Platform (2023-Present)
- AI-powered career readiness platform
- Tech: Python, FastAPI, React, PostgreSQL, Gemini API
- GitHub: github.com/johndoe/skillora

CERTIFICATIONS
AWS Certified Solutions Architect - Associate (2022)
Credential ID: AWS-CSAA-12345678
"""

    # Mock ai_settings to have a dummy API key for testing
    with patch.object(ai_settings, 'gemini_api_key', 'test_gemini_key'):
        with patch.object(ai_settings, 'groq_api_key', 'test_groq_key'):
            with patch.object(ai_settings, 'openrouter_api_key', 'test_openrouter_key'):

                # Mock Gemini provider (default)
                with patch("ai.providers.gemini_provider.genai.Client") as mock_genai_client:
                    mock_client = MagicMock()
                    mock_response = MagicMock()
                    mock_response.text = json.dumps(mock_resume_response)
                    mock_client.models.generate_content.return_value = mock_response
                    mock_genai_client.return_value = mock_client

                    print("\n[1] Testing Day 1: Resume Analysis (Default: Gemini)...")
                    analysis = AIService.analyze_resume(resume_text)  # Uses default provider (Gemini)
                    print(f"-> Candidate Profile: {analysis.candidate_profile}")
                    print(f"-> Technical Skills: {analysis.technical_skills}")

                    print("\n[2] Testing Day 1: Skill Matching (Default: Gemini)...")
                    mock_client.models.generate_content.return_value.text = json.dumps(mock_skill_match_response)
                    match_result = AIService.match_skills(
                        candidate_skills=["Python", "FastAPI"],
                        required_skills=["Python", "FastAPI", "Docker", "Kubernetes"]
                    )
                    print(f"-> Match Score: {match_result.match_score}%")
                    print(f"-> Strengths: {match_result.strengths}")

                # Mock Groq provider (explicit override)
                print("\n[3] Testing Day 1 with Explicit Groq Override...")
                with patch("ai.providers.groq_provider.Groq") as mock_groq:
                    mock_groq_client = MagicMock()
                    mock_groq_resp = MagicMock()
                    mock_groq_choice = MagicMock()
                    mock_groq_choice.message.content = json.dumps(mock_resume_response)
                    mock_groq_resp.choices = [mock_groq_choice]
                    mock_groq_client.chat.completions.create.return_value = mock_groq_resp
                    mock_groq.return_value = mock_groq_client

                    analysis_groq = AIService.analyze_resume(resume_text, provider_override="groq")
                    print(f"-> Candidate Profile (Groq): {analysis_groq.candidate_profile}")

                # Mock OpenRouter provider (explicit override)
                print("\n[4] Testing Day 1 with Explicit OpenRouter Override...")
                with patch("ai.providers.openrouter_provider.httpx.Client") as mock_httpx:
                    mock_httpx_client = MagicMock()
                    mock_httpx_resp = MagicMock()
                    mock_httpx_resp.status_code = 200
                    mock_httpx_resp.json.return_value = {"choices": [{"message": {"content": json.dumps(mock_resume_response)}}]}
                    mock_httpx_client.post.return_value = mock_httpx_resp
                    mock_httpx.return_value.__enter__.return_value = mock_httpx_client

                    analysis_or = AIService.analyze_resume(resume_text, provider_override="openrouter")
                    print(f"-> Candidate Profile (OpenRouter): {analysis_or.candidate_profile}")

                # ===== DAY 2: Resume Extraction =====
                print("\n[5] Testing Day 2: Resume Extraction (Default: Gemini)...")
                with patch("ai.providers.gemini_provider.genai.Client") as mock_genai_client:
                    mock_client = MagicMock()
                    mock_response = MagicMock()
                    mock_response.text = json.dumps(mock_extraction_response)
                    mock_client.models.generate_content.return_value = mock_response
                    mock_genai_client.return_value = mock_client

                    extraction = extract_resume_information(resume_text)
                    print(f"-> Technical Skills: {len(extraction.technical_skills)} extracted")
                    for s in extraction.technical_skills[:3]:
                        print(f"    - {s.skill_name} (evidence: {s.evidence})")
                    print(f"-> Soft Skills: {len(extraction.soft_skills)} extracted")
                    print(f"-> Education: {len(extraction.education)} entries")
                    print(f"-> Work Experience: {len(extraction.work_experience)} entries")
                    for exp in extraction.work_experience:
                        print(f"    - {exp.title} at {exp.company} (internship: {exp.is_internship})")
                    print(f"-> Internships: {len(extraction.internships)} entries")
                    print(f"-> Projects: {len(extraction.projects)} entries")
                    print(f"-> Certifications: {len(extraction.certifications)} entries")
                    print(f"-> Missing Info: {extraction.missing_information}")

                # Test with explicit provider overrides for Day 2
                print("\n[6] Testing Day 2: Resume Extraction with Groq Override...")
                with patch("ai.providers.groq_provider.Groq") as mock_groq:
                    mock_groq_client = MagicMock()
                    mock_groq_resp = MagicMock()
                    mock_groq_choice = MagicMock()
                    mock_groq_choice.message.content = json.dumps(mock_extraction_response)
                    mock_groq_resp.choices = [mock_groq_choice]
                    mock_groq_client.chat.completions.create.return_value = mock_groq_resp
                    mock_groq.return_value = mock_groq_client

                    extraction_groq = extract_resume_information(resume_text, provider_override="groq")
                    print(f"-> Technical Skills (Groq): {len(extraction_groq.technical_skills)} extracted")

                print("\n[7] Testing Day 2: Resume Extraction with OpenRouter Override...")
                with patch("ai.providers.openrouter_provider.httpx.Client") as mock_httpx:
                    mock_httpx_client = MagicMock()
                    mock_httpx_resp = MagicMock()
                    mock_httpx_resp.status_code = 200
                    mock_httpx_resp.json.return_value = {"choices": [{"message": {"content": json.dumps(mock_extraction_response)}}]}
                    mock_httpx_client.post.return_value = mock_httpx_resp
                    mock_httpx.return_value.__enter__.return_value = mock_httpx_client

                    extraction_or = extract_resume_information(resume_text, provider_override="openrouter")
                    print(f"-> Technical Skills (OpenRouter): {len(extraction_or.technical_skills)} extracted")

                print("\n=== Integration Demo Completed Successfully! ===")
                print("Note: All tests used mocked API responses. Configure real API keys in .env for live testing.")

if __name__ == "__main__":
    run_integration_demo()

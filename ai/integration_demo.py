import os
import sys
from unittest.mock import patch, MagicMock

# Ensure we can import backend modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.ai.services.ai_service import AIService
from backend.app.ai.config import ai_settings

def run_integration_demo():
    print("=== Skillora Cloud AI Integration Demo (Mocked Test Mode) ===")
    print("Default Provider: Google Gemini (gemini-2.5-flash)")

    # Mock resume analysis response
    mock_resume_response = '''{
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
    }'''

    # Mock skill matching response
    mock_skill_match_response = '''{
        "match_score": 66.7,
        "strengths": ["Python", "FastAPI"],
        "weaknesses": ["Docker", "Kubernetes"],
        "skill_gaps": [
            {"skill_name": "Docker", "status": "missing", "priority": "high"},
            {"skill_name": "Kubernetes", "status": "missing", "priority": "medium"}
        ]
    }'''

    # Mock ai_settings to have a dummy API key for testing
    with patch.object(ai_settings, 'gemini_api_key', 'test_gemini_key'):
        with patch.object(ai_settings, 'groq_api_key', 'test_groq_key'):
            with patch.object(ai_settings, 'openrouter_api_key', 'test_openrouter_key'):

                # Mock Gemini provider (default)
                with patch("backend.app.ai.providers.gemini_provider.genai.Client") as mock_genai_client:
                    mock_client = MagicMock()
                    mock_response = MagicMock()
                    # First call: resume analysis
                    mock_response.text = mock_resume_response
                    mock_client.models.generate_content.return_value = mock_response
                    mock_genai_client.return_value = mock_client

                    print("\n[1] Testing Resume Analysis (Default: Gemini)...")
                    resume_text = "John Doe | Software Engineer | Python, FastAPI, SQLite | Experience: TechCorp"
                    analysis = AIService.analyze_resume(resume_text)  # Uses default provider (Gemini)
                    print(f"-> Candidate Profile: {analysis.candidate_profile}")
                    print(f"-> Technical Skills: {analysis.technical_skills}")
                    print(f"-> Achievements: {analysis.achievements}")

                    print("\n[2] Testing Skill Matching (Default: Gemini)...")
                    # Update mock for skill matching
                    mock_client.models.generate_content.return_value.text = mock_skill_match_response
                    match_result = AIService.match_skills(
                        candidate_skills=["Python", "FastAPI"],
                        required_skills=["Python", "FastAPI", "Docker", "Kubernetes"]
                    )
                    print(f"-> Match Score: {match_result.match_score}%")
                    print(f"-> Strengths: {match_result.strengths}")
                    print(f"-> Weaknesses: {match_result.weaknesses}")
                    print(f"-> Skill Gaps:")
                    for gap in match_result.skill_gaps:
                        print(f"    - {gap.skill_name}: {gap.status} (priority: {gap.priority})")

                # Mock Groq provider (explicit override)
                print("\n[3] Testing with Explicit Groq Override...")
                with patch("backend.app.ai.providers.groq_provider.Groq") as mock_groq:
                    mock_groq_client = MagicMock()
                    mock_groq_resp = MagicMock()
                    mock_groq_choice = MagicMock()
                    mock_groq_choice.message.content = mock_resume_response
                    mock_groq_resp.choices = [mock_groq_choice]
                    mock_groq_client.chat.completions.create.return_value = mock_groq_resp
                    mock_groq.return_value = mock_groq_client

                    analysis_groq = AIService.analyze_resume(resume_text, provider_override="groq")
                    print(f"-> Candidate Profile (Groq): {analysis_groq.candidate_profile}")

                # Mock OpenRouter provider (explicit override)
                print("\n[4] Testing with Explicit OpenRouter Override...")
                with patch("backend.app.ai.providers.openrouter_provider.httpx.Client") as mock_httpx:
                    mock_httpx_client = MagicMock()
                    mock_httpx_resp = MagicMock()
                    mock_httpx_resp.status_code = 200
                    mock_httpx_resp.json.return_value = {"choices": [{"message": {"content": mock_resume_response}}]}
                    mock_httpx_client.post.return_value = mock_httpx_resp
                    mock_httpx.return_value.__enter__.return_value = mock_httpx_client

                    analysis_or = AIService.analyze_resume(resume_text, provider_override="openrouter")
                    print(f"-> Candidate Profile (OpenRouter): {analysis_or.candidate_profile}")

                print("\n=== Integration Demo Completed Successfully! ===")
                print("Note: All tests used mocked API responses. Configure real API keys in .env for live testing.")

if __name__ == "__main__":
    run_integration_demo()

"""Tests for Skillora Day 6 Interview Practice Service.

Tests use mocked provider responses - no real API keys or paid API calls required.
"""

import pytest
from unittest.mock import patch, MagicMock
import json

from ai.services.interview_service import (
    generate_interview_questions,
    evaluate_interview_answer,
)
from ai.schemas.day6_schemas import (
    InterviewQuestionsRequest,
    InterviewQuestionsResponse,
    InterviewQuestion,
    InterviewEvaluationRequest,
    InterviewEvaluationResponse,
)


class TestInterviewQuestionGeneration:
    """Test interview question generation with mocked provider."""

    @pytest.fixture
    def mock_questions_response(self):
        """Mock LLM response for question generation."""
        return {
            "questions": [
                {
                    "question_id": 1,
                    "question": "Describe how you would design a scalable rate limiter for a high-traffic API.",
                    "category": "Technical",
                    "difficulty": "Hard",
                    "expected_answer_points": [
                        "Token bucket or sliding window algorithm",
                        "Distributed implementation with Redis",
                        "Handling race conditions",
                        "Monitoring and alerting"
                    ],
                    "skill_tags": ["System Design", "Redis", "Distributed Systems"],
                    "follow_up_hints": [
                        "How would you handle multi-region deployments?",
                        "What about rate limit fairness?"
                    ]
                },
                {
                    "question_id": 2,
                    "question": "Tell me about a time you had to debug a production issue under pressure.",
                    "category": "Behavioral",
                    "difficulty": "Medium",
                    "expected_answer_points": [
                        "STAR method structure",
                        "Root cause identification",
                        "Communication with stakeholders",
                        "Preventive measures implemented"
                    ],
                    "skill_tags": ["Debugging", "Communication", "Incident Response"],
                    "follow_up_hints": [
                        "What would you do differently next time?",
                        "How did you prioritize during the incident?"
                    ]
                },
                {
                    "question_id": 3,
                    "question": "How would you handle a situation where a team member consistently misses deadlines?",
                    "category": "Situational",
                    "difficulty": "Medium",
                    "expected_answer_points": [
                        "Private conversation approach",
                        "Root cause analysis",
                        "Support and resources offered",
                        "Clear expectations and follow-up"
                    ],
                    "skill_tags": ["Leadership", "Team Management", "Communication"],
                    "follow_up_hints": [
                        "What if the issue persists after coaching?",
                        "How do you balance empathy with accountability?"
                    ]
                }
            ]
        }

    @pytest.fixture
    def sample_request(self):
        return InterviewQuestionsRequest(
            job_title="Senior Backend Engineer",
            job_description="We are looking for a Senior Backend Engineer with 5+ years experience in Python, FastAPI, PostgreSQL, Docker, and Kubernetes. Experience with GraphQL and Redis is a plus. Responsibilities include designing scalable APIs, optimizing database performance, and mentoring junior engineers.",
            candidate_skills=["Python", "FastAPI", "PostgreSQL", "Docker"],
            missing_skills=["Kubernetes", "GraphQL", "Redis"],
            num_questions=5,
            categories=["Technical", "Behavioral", "Situational"],
            provider_override="gemini"
        )

    def test_generate_questions_returns_valid_response(self, mock_questions_response, sample_request):
        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_questions_response)):
                result = generate_interview_questions(sample_request)

        assert isinstance(result, InterviewQuestionsResponse)
        assert result.job_title == "Senior Backend Engineer"
        assert result.total_questions == 3
        assert len(result.questions) == 3
        assert "Technical" in result.categories_covered
        assert "Behavioral" in result.categories_covered
        assert "Situational" in result.categories_covered
        assert result.disclaimer is not None

    def test_question_structure_valid(self, mock_questions_response, sample_request):
        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_questions_response)):
                result = generate_interview_questions(sample_request)

        for q in result.questions:
            assert isinstance(q, InterviewQuestion)
            assert q.question_id >= 1
            assert len(q.question) > 10
            assert q.category in ["Technical", "Behavioral", "Situational"]
            assert q.difficulty in ["Easy", "Medium", "Hard"]
            assert isinstance(q.expected_answer_points, list)
            assert isinstance(q.skill_tags, list)
            assert isinstance(q.follow_up_hints, list)

    def test_expected_answer_points_present(self, mock_questions_response, sample_request):
        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_questions_response)):
                result = generate_interview_questions(sample_request)

        for q in result.questions:
            assert len(q.expected_answer_points) > 0
            # Each point should be non-empty
            for point in q.expected_answer_points:
                assert len(point) > 5

    def test_difficulty_distribution_respected(self, sample_request):
        """Test that difficulty mix is respected when provided."""
        request = InterviewQuestionsRequest(
            job_title="Test Role",
            job_description="Test description",
            num_questions=5,
            difficulty_mix={"Easy": 2, "Medium": 2, "Hard": 1},
        )

        mock_response = {
            "questions": [
                {"question_id": i+1, "question": f"Q{i+1}", "category": "Technical",
                 "difficulty": ["Easy", "Easy", "Medium", "Medium", "Hard"][i],
                 "expected_answer_points": [], "skill_tags": [], "follow_up_hints": []}
                for i in range(5)
            ]
        }

        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_response)):
                result = generate_interview_questions(request)

        difficulties = [q.difficulty for q in result.questions]
        assert difficulties.count("Easy") == 2
        assert difficulties.count("Medium") == 2
        assert difficulties.count("Hard") == 1

    def test_category_filtering(self, sample_request):
        """Test that only requested categories are included."""
        request = InterviewQuestionsRequest(
            job_title="Test Role",
            job_description="Test description",
            num_questions=3,
            categories=["Technical"],  # Only Technical
        )

        mock_response = {
            "questions": [
                {"question_id": 1, "question": "Technical Q1", "category": "Technical", "difficulty": "Medium", "expected_answer_points": [], "skill_tags": [], "follow_up_hints": []},
                {"question_id": 2, "question": "Technical Q2", "category": "Technical", "difficulty": "Medium", "expected_answer_points": [], "skill_tags": [], "follow_up_hints": []},
                {"question_id": 3, "question": "Technical Q3", "category": "Technical", "difficulty": "Medium", "expected_answer_points": [], "skill_tags": [], "follow_up_hints": []},
            ]
        }

        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_response)):
                result = generate_interview_questions(request)

        assert all(q.category == "Technical" for q in result.questions)

    def test_skill_tags_include_missing_skills(self, mock_questions_response, sample_request):
        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_questions_response)):
                result = generate_interview_questions(sample_request)

        all_tags = [tag for q in result.questions for tag in q.skill_tags]
        # Should reference missing skills
        assert any("Kubernetes" in tag or "GraphQL" in tag or "Redis" in tag for tag in all_tags)


class TestInterviewAnswerEvaluation:
    """Test interview answer evaluation with mocked provider."""

    @pytest.fixture
    def mock_evaluation_response(self):
        """Mock LLM response for answer evaluation."""
        return {
            "score": 72.5,
            "feedback": "Good understanding of rate limiting concepts but missed key distributed systems considerations.",
            "strengths": [
                "Correctly identified token bucket algorithm",
                "Mentioned Redis for storage",
                "Clear explanation of basic mechanism"
            ],
            "missing_concepts": [
                "Distributed rate limiting with Redis cluster",
                "Race condition handling with Lua scripts",
                "Monitoring and alerting strategy"
            ],
            "improvement_suggestions": [
                "Study Redis Lua scripting for atomic operations",
                "Review distributed rate limiting patterns (sliding window log)",
                "Practice system design with scalability constraints"
            ]
        }

    @pytest.fixture
    def sample_evaluation_request(self):
        return InterviewEvaluationRequest(
            question="Describe how you would design a scalable rate limiter for a high-traffic API.",
            candidate_answer="I would use a token bucket algorithm with Redis. Each user gets a bucket with tokens that refill over time. When a request comes in, we check if there are tokens available. If yes, allow and decrement. If no, reject. This is simple and works well.",
            job_title="Senior Backend Engineer",
            expected_answer_points=[
                "Token bucket or sliding window algorithm",
                "Distributed implementation with Redis",
                "Handling race conditions",
                "Monitoring and alerting"
            ],
            category="Technical",
            provider_override="gemini"
        )

    def test_evaluate_returns_valid_response(self, mock_evaluation_response, sample_evaluation_request):
        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_evaluation_response)):
                result = evaluate_interview_answer(sample_evaluation_request)

        assert isinstance(result, InterviewEvaluationResponse)
        assert 0.0 <= result.score <= 100.0
        assert len(result.feedback) > 10
        assert isinstance(result.strengths, list)
        assert isinstance(result.missing_concepts, list)
        assert isinstance(result.improvement_suggestions, list)
        assert result.disclaimer is not None
        assert "AI estimate" in result.disclaimer

    def test_score_bounds_enforced(self, sample_evaluation_request):
        """Test that score is clamped to 0-100 range."""
        mock_response_high = {"score": 150.0, "feedback": "test", "strengths": [], "missing_concepts": [], "improvement_suggestions": []}
        mock_response_low = {"score": -50.0, "feedback": "test", "strengths": [], "missing_concepts": [], "improvement_suggestions": []}

        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_response_high)):
                result = evaluate_interview_answer(sample_evaluation_request)
            assert result.score == 100.0

            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_response_low)):
                result = evaluate_interview_answer(sample_evaluation_request)
            assert result.score == 0.0

    def test_missing_concepts_reference_expected_points(self, mock_evaluation_response, sample_evaluation_request):
        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_evaluation_response)):
                result = evaluate_interview_answer(sample_evaluation_request)

        # Missing concepts should relate to expected points
        assert len(result.missing_concepts) > 0
        for concept in result.missing_concepts:
            assert len(concept) > 5

    def test_improvement_suggestions_actionable(self, mock_evaluation_response, sample_evaluation_request):
        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_evaluation_response)):
                result = evaluate_interview_answer(sample_evaluation_request)

        assert len(result.improvement_suggestions) > 0
        for sugg in result.improvement_suggestions:
            assert len(sugg) > 10
            # Should contain actionable language
            assert any(kw in sugg.lower() for kw in ["study", "review", "practice", "learn", "implement", "read"])

    def test_behavioral_category_evaluation(self, sample_evaluation_request):
        """Test evaluation works for behavioral questions."""
        behavioral_request = InterviewEvaluationRequest(
            question="Tell me about a time you had to debug a production issue under pressure.",
            candidate_answer="We had a memory leak in production. I used profiling tools to identify the issue, found it was a connection pool not being closed. I fixed it and added monitoring.",
            job_title="Senior Backend Engineer",
            expected_answer_points=[
                "STAR method structure",
                "Root cause identification",
                "Communication with stakeholders",
                "Preventive measures implemented"
            ],
            category="Behavioral",
            provider_override="gemini"
        )

        mock_response = {
            "score": 65.0,
            "feedback": "Good technical resolution but lacked STAR structure and stakeholder communication details.",
            "strengths": ["Identified root cause", "Implemented fix and monitoring"],
            "missing_concepts": ["STAR method structure", "Stakeholder communication during incident", "Post-mortem process"],
            "improvement_suggestions": ["Practice STAR method for behavioral questions", "Include communication steps in incident responses", "Document post-mortem process"]
        }

        with patch("ai.providers.factory.ProviderFactory.get_provider") as mock_factory:
            mock_provider = MagicMock()
            mock_factory.return_value = mock_provider
            with patch.object(mock_provider, 'generate_text', return_value=json.dumps(mock_response)):
                result = evaluate_interview_answer(behavioral_request)

        assert result.score == 65.0
        assert "STAR" in " ".join(result.missing_concepts)


class TestInterviewSchemaValidation:
    """Test schema validation for interview models."""

    def test_interview_question_validation(self):
        q = InterviewQuestion(
            question_id=1,
            question="Test question?",
            category="Technical",
            difficulty="Medium",
            expected_answer_points=["Point 1"],
            skill_tags=["Skill1"],
            follow_up_hints=["Hint 1"]
        )
        assert q.category == "Technical"
        assert q.difficulty == "Medium"

    def test_interview_question_defaults(self):
        q = InterviewQuestion(
            question_id=1,
            question="Test question?",
            category="Behavioral",
        )
        assert q.difficulty == "Medium"
        assert q.expected_answer_points == []
        assert q.skill_tags == []
        assert q.follow_up_hints == []

    def test_evaluation_response_disclaimer_required(self):
        resp = InterviewEvaluationResponse(
            score=80.0,
            feedback="Good",
            strengths=["A"],
            missing_concepts=["B"],
            improvement_suggestions=["C"],
        )
        assert "AI estimate" in resp.disclaimer
        assert "objective measure" in resp.disclaimer

    def test_questions_request_defaults(self):
        req = InterviewQuestionsRequest(
            job_title="Test",
            job_description="Desc",
        )
        assert req.num_questions == 5
        assert req.categories == ["Technical", "Behavioral", "Situational"]
        assert req.candidate_skills == []
        assert req.missing_skills == []
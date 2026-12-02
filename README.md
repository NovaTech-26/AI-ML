# Skillora – AI/ML

### Beyond the Resume. Ready for the Real World.

This repository contains the Artificial Intelligence and Machine Learning components developed for **Skillora**, an AI-powered career readiness platform.

## Project Overview

Skillora helps students and job seekers understand their skills, identify career gaps, prepare for interviews, and build personalised learning roadmaps.

## AI Features

- **Resume Analysis** – Analyse resumes and extract meaningful insights.
- **Job Description Analysis** – Understand job requirements.
- **Skill Matching** – Identify matching skills and missing skills.
- **Career Readiness Evaluation** – Assess preparation for career opportunities.
- **Learning Roadmap Generation** – Generate personalised learning plans.
- **Interview Question Generation** – Create relevant interview questions.
- **Interview Answer Evaluation** – Evaluate answers and provide feedback.

## AI Architecture

The AI module uses a cloud-based provider architecture.

- Google Gemini – Primary AI provider.
- Groq – Alternative AI provider.
- OpenRouter – Alternative AI provider.

Provider selection and model configuration are managed through environment variables.

## Tech Stack

- Python
- Google Gemini API
- Groq API
- OpenRouter API
- FastAPI integration
- Pytest

## Security

API keys and sensitive credentials must remain in backend environment variables (`.env`). Never commit secrets to GitHub.

## Project

**Skillora – AI-powered Career Readiness Platform**

Part of the NovaTech-26 team project.

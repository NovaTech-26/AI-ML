# Skillora AI/ML Module

Cloud AI provider integration for Skillora Career Readiness Platform.

## Overview

This package provides a unified interface for cloud LLM providers:
- **Google Gemini** (Primary default - `gemini-2.5-flash`)
- **Groq** (Alternative - `llama-3.3-70b-versatile`)
- **OpenRouter** (Alternative - `anthropic/claude-3.5-sonnet`)

## Features

- Zero local LLM dependencies (no Ollama)
- Common provider interface (`BaseProvider`)
- Strict error handling (6 custom exception types)
- No silent fallback - providers must be explicitly configured
- Comprehensive test suite with mocked responses
- 7 high-level AI services for resume analysis, job matching, interview prep, etc.

## Installation

```bash
pip install git+https://github.com/NovaTech-26/AI-ML.git@v0.1.0
```

Or for development:
```bash
git clone https://github.com/NovaTech-26/AI-ML.git
cd AI-ML
pip install -e .
```

## Quick Start

```python
from ai.services.ai_service import AIService

# Uses default provider (Gemini) from AI_PROVIDER=gemini
result = AIService.analyze_resume(resume_text="...")

# Override per-request
result = AIService.analyze_resume(resume_text="...", provider_override="groq")
```

## Configuration

Create a `.env` file with your API keys:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key          # optional
OPENROUTER_API_KEY=your_openrouter_key  # optional

GEMINI_MODEL=gemini-2.5-flash
GROQ_MODEL=llama-3.3-70b-versatile
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
```

## Documentation

See [ai/README.md](ai/README.md) for complete API reference, schemas, and integration guide.

## Testing

```bash
# Run all tests
python -m pytest ai/tests/ -v

# Run integration demo (mocked)
python ai/integration_demo.py
```

## License

Internal use only - Skillora Project
EOF

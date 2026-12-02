import json
from typing import Optional
from ..providers.factory import ProviderFactory
from ..schemas.ai_schemas import ResumeExtractionRequest, ResumeExtractionResponse
from ..exceptions import MalformedResponseError

def extract_resume_information(
    resume_text: str,
    provider_override: Optional[str] = None
) -> ResumeExtractionResponse:
    """
    Extracts structured information from a resume using a configured Cloud AI provider.

    Args:
        resume_text: Plain text extracted from resume (PDF/DOCX).
        provider_override: Optional AI provider name.

    Returns:
        ResumeExtractionResponse: Structured resume information.

    Raises:
        ValueError: If resume_text is empty.
        MalformedResponseError: If AI response cannot be parsed as JSON.
        ... and other provider-specific exceptions.
    """
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    provider = ProviderFactory.get_provider(provider_override)

    system_prompt = (
        "You are Skillora, an expert Resume Information Extractor. "
        "Extract detailed information from the candidate resume and return valid JSON "
        "matching the requested ResumeExtractionResponse structure. "
        "Include evidence from the text for all skills. Do not invent information. "
        "Return raw JSON without markdown code fences."
    )

    prompt = f"""
Extract the following information from the candidate resume:
1. Technical skills (with evidence)
2. Soft skills (with evidence)
3. Tools and technologies (with evidence)
4. Education entries (degree, institution, dates, details)
5. Work experience (title, company, dates, description, techs used)
6. Internship experience (title, company, dates, description, techs used)
7. Projects (name, description, techs, role, link)
8. Certifications (name, issuer, dates, credential ID)
9. Missing or unclear information

If information is missing, leave empty list or null.
Always include supporting text (evidence) for skills where applicable.

RESUME TEXT:
{resume_text}
"""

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
        raise MalformedResponseError(f"Failed to parse resume extraction JSON: {e}. Raw: {raw_response}")

    return ResumeExtractionResponse(**data)

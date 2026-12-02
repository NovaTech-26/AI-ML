import json
import re
from typing import Optional
from ..providers.factory import ProviderFactory
from ..schemas.ai_schemas import JobAnalysisResponse
from ..exceptions import MalformedResponseError


# Helper: normalize whitespace for comparison
_WS_PATTERN = re.compile(r'\s+')


def _normalize_ws(text: str) -> str:
    """Normalize whitespace: collapse runs of whitespace to single space, strip."""
    return _WS_PATTERN.sub(' ', text).strip()


def analyze_job_description(
    job_description_text: str,
    provider_override: Optional[str] = None
) -> JobAnalysisResponse:
    """
    Analyzes a job description and extracts structured information using a configured Cloud AI provider.

    Args:
        job_description_text: Plain text extracted from job description.
        provider_override: Optional AI provider name (groq, gemini, openrouter).

    Returns:
        JobAnalysisResponse: Structured job analysis information.

    Raises:
        ValueError: If job_description_text is empty or whitespace-only.
        MalformedResponseError: If AI response cannot be parsed as JSON.
        ... and other provider-specific exceptions.
    """
    if not job_description_text or not job_description_text.strip():
        raise ValueError("Job description text cannot be empty.")

    provider = ProviderFactory.get_provider(provider_override)

    system_prompt = (
        "You are Skillora, an expert Job Description Analyzer. "
        "Extract detailed information from the job description and return valid JSON "
        "matching the requested JobAnalysisResponse structure. "
        "Clearly distinguish REQUIRED skills/qualifications from PREFERRED ones. "
        "Include evidence from the text for all extracted items. Do not invent information. "
        "Return raw JSON without markdown code fences."
    )

    prompt = f"""
Extract the following information from the job description:

1. JOB TITLE: The exact job title/position name
2. REQUIRED TECHNICAL SKILLS: Must-have technical skills with evidence from text (is_required: true)
3. PREFERRED TECHNICAL SKILLS: Nice-to-have technical skills with evidence from text (is_required: false)
4. SOFT SKILLS: Required soft skills with evidence
5. EDUCATION REQUIREMENTS: Degrees/fields of study with evidence, mark required vs preferred
6. EXPERIENCE REQUIREMENTS: Years of experience required/preferred with evidence
7. RESPONSIBILITIES: Key job responsibilities with evidence
8. TOOLS & TECHNOLOGIES: Required tools/technologies with evidence
9. IMPORTANT QUALIFICATIONS: Certifications, clearances, licenses with evidence, mark required vs preferred

For each item, include the exact supporting text (evidence) from the job description.
If information is missing, leave empty list or null.
Never invent requirements, skills, qualifications, or experience that are not present in the job description.

JOB DESCRIPTION TEXT:
{job_description_text}
"""

    raw_response = provider.generate_text(
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    # Validate provider response before processing
    if raw_response is None or raw_response == "" or not isinstance(raw_response, str):
        raise MalformedResponseError(
            "Provider returned an invalid response (None, empty, or non-string). "
            "Check provider configuration and API keys."
        )

    try:
        cleaned = raw_response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        data = json.loads(cleaned.strip())
    except Exception as e:
        raise MalformedResponseError(f"Failed to parse job analysis JSON: {e}")

    # Validate that evidence strings appear in the original job description text
    _validate_evidence(job_description_text, data)

    return JobAnalysisResponse(**data)


def _validate_evidence(job_description_text: str, data: dict) -> None:
    """
    Validate that all non-empty evidence strings from the AI response
    actually occur in the original job description text (allowing for
    reasonable whitespace differences).

    Raises:
        MalformedResponseError: If fabricated evidence is detected.
    """
    # Normalize the job description once
    norm_desc = _normalize_ws(job_description_text)

    # Collect all evidence strings from the data structure
    evidence_locations: list[tuple[str, str]] = []  # (field_name, evidence_text)

    def _collect_evidence(obj, prefix: str = "") -> None:
        """Recursively collect evidence strings from the data dict."""
        if not isinstance(obj, dict):
            return
        for key, value in obj.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if key == "evidence" and isinstance(value, str) and value.strip():
                evidence_locations.append((full_key, value))
            elif isinstance(value, dict):
                _collect_evidence(value, full_key)
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        _collect_evidence(item, f"{full_key}[{i}]")

    _collect_evidence(data)

    # Validate each piece of evidence
    for field_name, evidence in evidence_locations:
        norm_evidence = _normalize_ws(evidence)
        if not norm_evidence:
            continue  # Skip empty evidence after stripping
        # Check if the normalized evidence appears in the normalized job description
        if norm_evidence not in norm_desc:
            raise MalformedResponseError(
                f"Fabricated evidence detected in {field_name}: '{evidence[:80]}...' "
                f"does not appear in the original job description. "
                f"Evidence must be traceable to the input text."
            )
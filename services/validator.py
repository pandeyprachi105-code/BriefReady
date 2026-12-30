import re
from difflib import SequenceMatcher


VALID_STATUSES = {"Confirmed", "Unclear"}

VALID_PRIORITIES = {"High", "Medium", "Low"}


def normalize_text(text):
    """Normalize text for evidence comparison."""

    return re.sub(r"\s+", " ", str(text)).strip().casefold()


def verify_quote(original_text, quote):
    """
    Verify whether an AI-generated source quote
    exists in the original project request.
    """

    if not quote or not isinstance(quote, str):
        return False

    original = normalize_text(original_text)
    evidence = normalize_text(quote)

    if evidence in original:
        return True

    return False


def validate_requirements(original_text, requirements):
    """
    Validate AI-generated requirements.
    Unsupported evidence is never accepted as confirmed.
    """

    validated = []

    for item in requirements:

        if not isinstance(item, dict):
            continue

        status = item.get("status", "")

        quote = item.get("source_quote", "")

        if status not in VALID_STATUSES:
            continue

        if verify_quote(original_text, quote):

            item["evidence_verified"] = True

        else:

            item["evidence_verified"] = False

            if status == "Confirmed":
                item["status"] = "Unverified"

            item["source_quote"] = ""

        validated.append(item)

    return validated


def validate_analysis(original_text, analysis):

    if not isinstance(analysis, dict):
        raise ValueError("Invalid analysis data.")

    requirements = analysis.get("requirements", [])

    if not isinstance(requirements, list):
        requirements = []

    analysis["requirements"] = validate_requirements(
        original_text,
        requirements
    )

    # Validate ambiguous terms.

    ambiguous_terms = analysis.get("ambiguous_terms", [])

    if not isinstance(ambiguous_terms, list):
        ambiguous_terms = []

    valid_ambiguous_terms = []

    for item in ambiguous_terms:

        if not isinstance(item, dict):
            continue

        quote = item.get("source_quote", "")

        if verify_quote(original_text, quote):
            valid_ambiguous_terms.append(item)

    analysis["ambiguous_terms"] = valid_ambiguous_terms

    # Validate question priorities.

    questions = analysis.get("client_questions", [])

    if not isinstance(questions, list):
        questions = []

    for question in questions:

        if not isinstance(question, dict):
            continue

        if question.get("priority") not in VALID_PRIORITIES:
            question["priority"] = "Medium"

    analysis["client_questions"] = questions

    return analysis
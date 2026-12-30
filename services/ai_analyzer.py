import os
import json
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

client = genai.Client(api_key=API_KEY) if API_KEY else None


# --------------------------------------------------
# JSON RESPONSE CLEANER
# --------------------------------------------------

def clean_json_response(response_text):
    """
    Clean and parse Gemini's JSON response.
    """

    if not response_text:
        raise ValueError("Gemini returned an empty response.")

    response_text = response_text.strip()

    # Remove Markdown JSON code fences
    if response_text.startswith("```"):
        lines = response_text.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        response_text = "\n".join(lines).strip()

    try:
        return json.loads(response_text)

    except json.JSONDecodeError as error:
        print("Gemini returned invalid JSON.")
        print(f"JSON error: {error}")
        print(f"Response excerpt: {response_text[:1500]}")

        raise ValueError(
            "Gemini returned an invalid JSON response. "
            "Please try again."
        ) from error

# --------------------------------------------------
# GEMINI RETRY HANDLER
# --------------------------------------------------

def generate_with_retry(prompt, max_attempts=3):
    """
    Generate content using Gemini.
    Automatically retry temporary 503 errors.
    """

    for attempt in range(max_attempts):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    response_mime_type="application/json"
                )
            )

            return response

        except Exception as error:

            error_message = str(error).upper()
            status_code = getattr(error, "code", None)

            is_temporary_error = (
                status_code in (429, 500, 502, 503, 504)
                or any(
                    code in error_message
                    for code in (
                        "429",
                        "500",
                        "502",
                        "503",
                        "504",
                        "UNAVAILABLE",
                        "RESOURCE_EXHAUSTED",
                        "INTERNAL",
                        "DEADLINE_EXCEEDED"
                    )
                )
            )

            if is_temporary_error and attempt < max_attempts - 1:

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds. "
                    f"Attempt {attempt + 2}/{max_attempts}"
                )

                time.sleep(wait_time)

            elif is_temporary_error:

                raise RuntimeError(
                    "Gemini is temporarily unavailable or busy. "
                    "Please try again in a few minutes."
                ) from error

            else:
                raise


# --------------------------------------------------
# MAIN PROJECT ANALYZER
# --------------------------------------------------

def analyze_request(project_request):

    if not project_request or not project_request.strip():
        raise ValueError("Please enter a project description.")

    if client is None:
        raise RuntimeError(
            "Gemini API key is missing. Please configure GEMINI_API_KEY "
            "in your .env file."
        )

    prompt = f"""
You are BriefReady, an expert AI project requirement analyst.

Your job is to convert vague client project requests into clear,
structured and actionable project briefs.

Analyze the following client request carefully.

CLIENT REQUEST:
{project_request}


IMPORTANT RULES:

1. Never invent requirements, features, deadlines or responsibilities.

2. Clearly distinguish between:
   - Confirmed requirements
   - Unclear requirements
   - Missing information
   - Ambiguous terms

3. A requirement is CONFIRMED only when explicitly supported by
   the client's request.

4. A requirement is UNCLEAR when the client mentions it but uses
   vague or subjective language.

5. Missing information means important project details that the
   client has not provided.

6. Ambiguous terms are words or expressions that could have
   multiple interpretations.

7. Include exact short quotations from the original request
   as source_quote wherever applicable.

8. Do not assume that missing details are confirmed.

9. The project brief must contain confirmed information only.
   Mark unavailable information as "To be confirmed".

10. Generate practical clarification questions for the client.

11. Give each clarification question a priority:
    High, Medium or Low.

12. Keep the analysis professional, clear and useful for
    freelancers, developers and small teams.


RETURN VALID JSON ONLY.

Use exactly this JSON structure:

{{
    "project_title": "Short and meaningful project title",

    "summary": "Short summary of the client's request",

    "requirements": [
        {{
            "requirement": "Requirement description",
            "category": "Feature, Design, Deliverable, Deadline, Constraint or other relevant category",
            "status": "confirmed or unclear",
            "source_quote": "Exact quotation from client request",
            "explanation": "Why this requirement has this status"
        }}
    ],

    "missing_information": [
        {{
            "field": "Missing information name",
            "explanation": "Why this information is needed"
        }}
    ],

    "ambiguous_terms": [
        {{
            "term": "Ambiguous expression",
            "source_quote": "Exact quotation",
            "explanation": "Why this expression is ambiguous"
        }}
    ],

    "project_brief": {{
        "project_overview": "Overview based only on confirmed information",

        "deliverables": [
            "Confirmed deliverable"
        ],

        "features": [
            "Confirmed feature"
        ],

        "constraints": [
            "Confirmed constraint"
        ],

        "deadline": "Confirmed deadline or To be confirmed",

        "responsibilities": [
            "Confirmed responsibility or To be confirmed"
        ],

        "acceptance_criteria": [
            "Confirmed acceptance criterion"
        ]
    }},

    "checklist": [
        {{
            "task": "Actionable task based on confirmed requirements",
            "status": "Pending"
        }}
    ],

    "client_questions": [
        {{
            "question": "Specific clarification question",
            "priority": "High, Medium or Low",
            "reason": "Why this question matters"
        }}
    ]
}}


ADDITIONAL INSTRUCTIONS:

- Use empty arrays when no items are available.
- Do not create fictional features.
- Do not convert vague statements into confirmed requirements.
- Keep the project title concise.
- Make checklist tasks practical and actionable.
- Ask questions that help resolve the most important uncertainties.
- Do not include Markdown formatting outside the JSON.
"""

    try:

        # Generate response with automatic retry handling
        response = generate_with_retry(prompt)

        # Parse Gemini JSON response
        analysis = clean_json_response(response.text)

        if not isinstance(analysis, dict):
            raise ValueError("Gemini returned an invalid analysis format.")

        return analysis

    except ValueError:
        raise

    except Exception as error:

        raise RuntimeError(
            f"Project analysis failed: {str(error)}"
        ) from error
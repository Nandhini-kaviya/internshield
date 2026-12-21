
import os
import json
import time
import random
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-4-hydrogen"
]

client = genai.Client(api_key=API_KEY) if API_KEY else None


def get_prompt(internship_text):

    return f"""
You are InternShield AI, an intelligent internship evaluation assistant.

Analyze the following internship information carefully.

INTERNSHIP INFORMATION:
{internship_text}

Return ONLY valid JSON. Do not use markdown or code fences.

Use this exact JSON structure:

{{
    "company_details": {{
        "company_name": "",
        "role": "",
        "location": "",
        "website": ""
    }},

    "authenticity": {{
        "status": "",
        "score": 0,
        "reason": "",
        "evidence_found": [],
        "missing_evidence": [],
        "warning_signs": []
    }},

    "fees": {{
        "status": "",
        "details": ""
    }},

    "scores": {{
        "company_credibility": 0,
        "internship_quality": 0,
        "skill_development": 0,
        "practical_experience": 0,
        "career_value": 0
    }},

    "skills": [],

    "skill_growth": {{
        "current_level": "",
        "target_level": "",
        "technical_skills": [],
        "tools_and_technologies": [],
        "soft_skills": [],
        "skills_to_develop": [],
        "learning_outcomes": []
    }},

    "practical_training": "",
    "mentorship": "",
    "certification": "",
    "career_value": "",

    "workflow": [
        {{
            "step": 1,
            "title": "",
            "description": ""
        }}
    ],

    "strengths": [],
    "warning_signs": [],
    "questions_to_ask": [],

    "final_verdict": {{
        "status": "",
        "summary": ""
    }}
}}

IMPORTANT RULES:

1. Analyze every detail given in the input.
2. Use simple, professional English.
3. Do not invent company names, websites, addresses or verification evidence.
4. Missing information is NOT proof of fraud.
5. Never claim that a company is officially verified without reliable evidence.
6. If company information is insufficient, explain what needs checking.
7. Identify payment requests, registration fees and suspicious conditions.
8. Explain what the intern may learn from the internship.
9. Identify relevant technical skills based on the internship role.
10. Suggest useful tools and technologies related to the role.
11. Suggest relevant soft skills and skills to improve.
12. Give realistic learning outcomes.
13. Create a practical internship workflow with 4 to 6 steps.
14. Each workflow step must have a title and useful description.
15. Generate all five performance scores from 0 to 100.
16. Scores must be based on available information, not guesses.
17. If information is insufficient, use a low score and explain why.
18. Do not give every score as zero when useful information is available.
19. Keep evidence_found and missing_evidence as separate lists.
20. If the role is known, suggest relevant skills even if the company
    has not provided a detailed syllabus. Do not present suggestions
    as confirmed training.
21. Do not return empty lists when useful suggestions can be made.
22. Use "Not available in the provided information" only when
    information genuinely cannot be determined.

Return valid JSON only.
"""


def extract_json(text):

    text = text.strip()

    # Remove markdown code fences if present
    text = re.sub(r"^```json\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


def safe_list(value):
    if isinstance(value, list):
        return value
    return []


def safe_dict(value):
    if isinstance(value, dict):
        return value
    return {}


def normalize_report(report):

    report = safe_dict(report)

    # Company details
    company = safe_dict(report.get("company_details"))

    report["company_details"] = {
        "company_name": company.get("company_name", "Not provided"),
        "role": company.get("role", "Not provided"),
        "location": company.get("location", "Not provided"),
        "website": company.get("website", "Not provided")
    }

    # Authenticity
    authenticity = safe_dict(report.get("authenticity"))

    report["authenticity"] = {
        "status": authenticity.get("status", "Needs Verification"),
        "score": authenticity.get("score", 0),
        "reason": authenticity.get("reason", "Insufficient information."),
        "evidence_found": safe_list(
            authenticity.get("evidence_found")
        ),
        "missing_evidence": safe_list(
            authenticity.get("missing_evidence")
        ),
        "warning_signs": safe_list(
            authenticity.get("warning_signs")
        )
    }

    # Fee analysis
    fees = safe_dict(report.get("fees"))

    report["fees"] = {
        "status": fees.get("status", "Not enough information"),
        "details": fees.get("details", "No fee information provided.")
    }

    # Performance scores
    scores = safe_dict(report.get("scores"))

    report["scores"] = {
        "company_credibility": scores.get("company_credibility", 0),
        "internship_quality": scores.get("internship_quality", 0),
        "skill_development": scores.get("skill_development", 0),
        "practical_experience": scores.get("practical_experience", 0),
        "career_value": scores.get("career_value", 0)
    }

    # Skills
    report["skills"] = safe_list(report.get("skills"))

    # Skill growth
    growth = safe_dict(report.get("skill_growth"))

    report["skill_growth"] = {
        "current_level": growth.get(
            "current_level", "Beginner"
        ),
        "target_level": growth.get(
            "target_level", "Intermediate"
        ),
        "technical_skills": safe_list(
            growth.get("technical_skills")
        ),
        "tools_and_technologies": safe_list(
            growth.get("tools_and_technologies")
        ),
        "soft_skills": safe_list(
            growth.get("soft_skills")
        ),
        "skills_to_develop": safe_list(
            growth.get("skills_to_develop")
        ),
        "learning_outcomes": safe_list(
            growth.get("learning_outcomes")
        )
    }

    # Internship experience
    report["practical_training"] = report.get(
        "practical_training", "Not provided"
    )

    report["mentorship"] = report.get(
        "mentorship", "Not provided"
    )

    report["certification"] = report.get(
        "certification", "Not provided"
    )

    report["career_value"] = report.get(
        "career_value", "Not provided"
    )

    # Workflow
    report["workflow"] = safe_list(report.get("workflow"))

    # Other sections
    report["strengths"] = safe_list(report.get("strengths"))
    report["warning_signs"] = safe_list(report.get("warning_signs"))
    report["questions_to_ask"] = safe_list(
        report.get("questions_to_ask")
    )

    # Final verdict
    verdict = safe_dict(report.get("final_verdict"))

    report["final_verdict"] = {
        "status": verdict.get("status", "Needs Further Review"),
        "summary": verdict.get(
            "summary", "More information is required."
        )
    }

    return report


def analyze_internship(internship_text):

    if not client:
        raise ValueError(
            "Gemini API key missing in .env file."
        )

    if not internship_text or not internship_text.strip():
        raise ValueError(
            "Internship details are empty."
        )

    prompt = get_prompt(internship_text)

    errors = []

    for model in MODELS:

        print(f"Trying Gemini model: {model}")

        for attempt in range(2):

            try:

                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2
                    )
                )

                if not response.text:
                    raise ValueError("Empty AI response.")

                report = extract_json(response.text)

                report = normalize_report(report)

                print(f"SUCCESS: {model}")

                return report

            except Exception as error:

                message = str(error)

                errors.append(
                    f"{model}: {message}"
                )

                print(
                    f"FAILED: {model}: {message}"
                )

                if "503" in message or "429" in message:

                    if attempt == 0:
                        time.sleep(
                            2 + random.uniform(0, 1)
                        )
                        continue

                    break

                if "404" in message:
                    break

                # Try another model for other model-specific errors
                if "not found" in message.lower():
                    break

                if isinstance(error, json.JSONDecodeError):
                    break

                if "Empty AI response" in message:
                    break

                # Authentication or API key errors
                if "API key" in message or "401" in message:
                    raise RuntimeError(
                        f"Gemini API authentication error: {message}"
                    )

                break

    raise RuntimeError(
        "All Gemini models failed to generate the report. "
        "Please try again later. Details: "
        + " | ".join(errors)
    )

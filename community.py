
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash-lite"

client = genai.Client(api_key=API_KEY) if API_KEY else None


def generate_feedback(title, company, content):

    if not client:
        raise ValueError("Gemini API key missing in .env")

    prompt = f"""
You are InternShield AI.

Review this student's internship experience.

Title: {title}
Company: {company or "Not provided"}
Experience: {content}

Treat the submitted experience as unverified information.
Do not assume allegations are proven facts.

Return ONLY valid JSON:

{{
    "summary": "Short review",
    "strengths": ["Strength 1", "Strength 2"],
    "suggestions": ["Suggestion 1", "Suggestion 2"],
    "missing_details": ["Missing detail 1"],
    "safety_note": "Important verification advice"
}}

Use simple English.
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.3
            )
        )

        if not response.text:
            raise ValueError("Empty AI response")

        feedback = json.loads(response.text)

        required = [
            "summary",
            "strengths",
            "suggestions",
            "missing_details",
            "safety_note"
        ]

        for key in required:
            if key not in feedback:
                raise ValueError(f"Missing AI feedback field: {key}")

        return feedback

    except Exception as error:
        raise RuntimeError(f"AI Feedback Error: {error}")

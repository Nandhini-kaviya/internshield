
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API KEY MISSING")
else:
    client = genai.Client(api_key=api_key)

    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents="Reply with only: InternShield AI Connected Successfully"
        )

        print("\nSUCCESS!")
        print(response.text)

    except Exception as e:
        print("\nFAILED!")
        print(e)

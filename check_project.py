
import os
import importlib

print("\n========== INTERNSHIELD PROJECT CHECK ==========\n")

files = [
    "app.py",
    "analyzer.py",
    "extractor.py",
    "community.py",
    "database.py",
    "requirements.txt",
    ".env",
    "templates/index.html",
    "templates/result.html",
    "templates/community.html",
    "templates/post.html",
    "static/style.css",
    "static/script.js"
]

print("1. FILE CHECK\n")

for file in files:
    if os.path.exists(file):
        print("[OK]      ", file)
    else:
        print("[MISSING] ", file)

print("\n2. PYTHON MODULE CHECK\n")

modules = [
    "flask",
    "dotenv",
    "google.genai",
    "pypdf",
    "docx",
    "PIL",
    "requests",
    "bs4"
]

for module in modules:
    try:
        importlib.import_module(module)
        print("[OK]      ", module)
    except Exception as e:
        print("[ERROR]   ", module, "-", str(e))

print("\n3. GEMINI KEY CHECK\n")

from dotenv import load_dotenv
load_dotenv()

key = os.getenv("GEMINI_API_KEY")

if key:
    print("[OK] Gemini API key detected")
else:
    print("[ERROR] Gemini API key missing")

print("\n========== CHECK COMPLETED ==========\n")

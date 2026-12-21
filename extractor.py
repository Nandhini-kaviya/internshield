
import os
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from docx import Document
from PIL import Image
import pytesseract


ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}


def extract_text(file_path=None, url=None, description=None):

    extracted_text = ""

    if file_path:

        extension = os.path.splitext(file_path)[1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise ValueError("Unsupported file format.")

        if extension == ".pdf":
            reader = PdfReader(file_path)

            for page in reader.pages:
                extracted_text += (page.extract_text() or "") + "\n"

        elif extension == ".docx":
            document = Document(file_path)

            for paragraph in document.paragraphs:
                extracted_text += paragraph.text + "\n"

        elif extension in [".png", ".jpg", ".jpeg"]:
            image = Image.open(file_path)
            extracted_text = pytesseract.image_to_string(image)

    elif url:

        if not url.startswith(("http://", "https://")):
            raise ValueError("Enter a valid website URL.")

        response = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        extracted_text = soup.get_text(separator=" ", strip=True)

    elif description:
        extracted_text = description

    if not extracted_text.strip():
        raise ValueError("No readable internship details found.")

    return extracted_text.strip()

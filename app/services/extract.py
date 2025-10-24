import io
import re
from typing import Dict, Optional

import phonenumbers
from pdfminer.high_level import extract_text as pdf_extract_text
from docx import Document

EMAIL_REGEX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Naive name regex (fallback): sequences of two capitalized words
NAME_REGEX = re.compile(r"\b([A-Z][a-z]+\s+[A-Z][a-z]+)\b")

SKILLS_LIST = {
    "python", "java", "javascript", "typescript", "react", "node", "fastapi", "django", "flask",
    "sql", "postgres", "mysql", "mongodb", "docker", "kubernetes", "aws", "gcp", "azure",
    "nlp", "machine learning", "ml", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch",
}

def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_email(text: str) -> Optional[str]:
    match = EMAIL_REGEX.search(text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    # Try to parse any international phone number
    for match in phonenumbers.PhoneNumberMatcher(text, None):
        number = phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.E164)
        return number
    return None


def extract_name(text: str) -> Optional[str]:
    # Heuristic: take the first line, or a capitalized pair
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if lines:
        first_line = lines[0]
        # Remove email/phone from the first line
        first_line = EMAIL_REGEX.sub("", first_line)
        first_line = re.sub(r"\+?\d[\d\s().-]{6,}", "", first_line)
        m = NAME_REGEX.search(first_line)
        if m:
            return normalize_text(m.group(1))
    m = NAME_REGEX.search(text)
    return normalize_text(m.group(1)) if m else None


def extract_skills(text: str) -> Optional[str]:
    lowered = text.lower()
    found = set()
    for skill in SKILLS_LIST:
        if skill in lowered:
            found.add(skill)
    if not found:
        return None
    # Return as comma-separated
    return ", ".join(sorted(found))


def extract_from_text(text: str) -> Dict[str, Optional[str]]:
    text_norm = normalize_text(text)
    return {
        "name": extract_name(text_norm),
        "email": extract_email(text_norm),
        "phone": extract_phone(text_norm),
        "skills": extract_skills(text_norm),
    }


def extract_from_pdf(pdf_bytes: bytes) -> Dict[str, Optional[str]]:
    with io.BytesIO(pdf_bytes) as bio:
        text = pdf_extract_text(bio)
    return extract_from_text(text)


def extract_from_docx(docx_bytes: bytes) -> Dict[str, Optional[str]]:
    with io.BytesIO(docx_bytes) as bio:
        doc = Document(bio)
    text = "\n".join(p.text for p in doc.paragraphs)
    return extract_from_text(text)

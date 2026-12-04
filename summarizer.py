import os

from dotenv import load_dotenv
from google import genai

load_dotenv() # to load the api key from .env file
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
MAX_CHARS = 200_000 # safety limit so a huge document doesn't break the request

class SummarizerError(Exception): # raised when something goes wrong while summarizing
    pass

def _get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SummarizerError(
            "GEMINI_API_KEY not found, add it to your .env file"
        )
    return genai.Client(api_key=api_key)

def _ask_ai(instruction, text):
    if not text or not text.strip():
        raise SummarizerError("The document is empty")

    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]  # cuts very long documents

    client = _get_client()
    prompt = f"{instruction}\n\nDOCUMENT:\n{text}"

    try:
        response = client.models.generate_content(model=MODEL, contents=prompt)
    except Exception as error:
        raise SummarizerError(f"Could not reach the AI service: {error}")

    if not response.text:
        raise SummarizerError("The AI returned an empty answer, try again")

    return response.text.strip()


def short_summary(text):
    instruction = (
        "Summarize the following document in 2-3 sentences and use plain, simple language"
    )
    return _ask_ai(instruction, text)

def detailed_summary(text):
    instruction = (
        "Write a detailed summary of the following document in 2-4 paragraphs, cover the main ideas and important details"
    )
    return _ask_ai(instruction, text)

def key_points(text):
    instruction = (
        "Identify the 5 most important points in the following document, then write exactly 5 lines, "
        "one point per line (no introduction and no extra text)"
    )
    answer = _ask_ai(instruction, text)

    points = []
    for line in answer.splitlines():
        cleaned = line.strip().lstrip("-*•0123456789. )").strip() # removes leading bullet points, numbers, and whitespace
        if cleaned:
            points.append(cleaned)

    return points[:5]
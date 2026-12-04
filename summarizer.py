import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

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

def _explain_error(error): # turns an API error code into a message the user can understand
    code = getattr(error, "code", None)
    if code == 429:
        return "Rate limit reached (for free tier), wait a minute and try again"
    if code in (401, 403):
        return "The API key was rejected, check GEMINI_API_KEY in your .env file"
    if code == 404:
        return "Model not found, check GEMINI_MODEL in your .env file"
    return f"The AI service rejected the request (code {code})"

def is_too_long(text): # lets the app warn the user before a long document gets cut
    return len(text) > MAX_CHARS

def _ask_ai(instruction, text, config=None):
    if not text or not text.strip():
        raise SummarizerError("The document is empty")

    if is_too_long(text):
        text = text[:MAX_CHARS]  # cuts very long documents

    client = _get_client()
    prompt = f"{instruction}\n\nDOCUMENT:\n{text}"

    try:
        response = client.models.generate_content(
            model=MODEL, contents=prompt, config=config
        )
    except genai_errors.ClientError as error: # problem with our request 
        raise SummarizerError(_explain_error(error))
    except genai_errors.ServerError: # problem on Google's side
        raise SummarizerError("The AI service had a temporary problem, try again later")
    except Exception as error: # anything else like no internet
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

def parse_json(raw): # turns the AI's answer into Python data
    cleaned = raw.strip()
    if cleaned.startswith("```"): # to check if the AI returned a code block instead of just JSON
        lines = cleaned.splitlines()[1:] # drop the opening fence line
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1] # drop the closing fence line
        cleaned = "\n".join(lines).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        raise SummarizerError("The AI returned invalid JSON, try again")

def generate_questions(text):
    instruction = (
        "Write 5 questions based on the following document, each with its own answer under it, "
        'and return ONLY a JSON list in this format, eg: [{"question": "...", "answer": "..."}]'
    )
    config = types.GenerateContentConfig(response_mime_type="application/json") # asks the AI for JSON
    raw = _ask_ai(instruction, text, config)
    data = parse_json(raw)

    if not isinstance(data, list):
        raise SummarizerError("The AI did not return the questions in the expected format")

    questions = []
    for item in data:
        if isinstance(item, dict) and "question" in item and "answer" in item:
            questions.append({
                "question": str(item["question"]).strip(),
                "answer": str(item["answer"]).strip(),
            })

    if len(questions) == 0:
        raise SummarizerError("The AI did not return any usable questions, try again")

    return questions[:5]

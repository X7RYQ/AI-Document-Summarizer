# Text extraction for TXT and PDF documents

import io
from pypdf import PdfReader
from pypdf.errors import PdfReadError

class ExtractionError(Exception): # raised whenever text can't be extracted, so the app can show the message
    pass

def read_bytes(file): 
    if hasattr(file, "read"): # checks if file has the .read() function, which differentiate it between a path and an uploaded file
        data = file.read()
        file.seek(0)  # rewind so it can be read again
        return data
    with open(file, "rb") as f: # opens file in binary as pdf is read in binary
        return f.read()

def read_txt(data): # try UTF-8 first, fall back to latin-1 for older encodings
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")

def read_pdf(data):
    try:
        fake_file = io.BytesIO(data) # wraps the raw bytes data into a file, for pdfreader to be able to read it
        reader = PdfReader(fake_file)
        if reader.is_encrypted:
            raise ExtractionError("This PDF is password-protected")
        text = ""
        for page in reader.pages:
            text += (page.extract_text() or "") + "\n"
    except PdfReadError as error:
        raise ExtractionError(f"Could not read PDF: {error}")
    return text

def clean_text(text):
    cleaned = []
    for line in text.splitlines():
        line = line.strip()
        if line != "":
            cleaned.append(line)
        elif len(cleaned) > 0 and cleaned[-1] != "":
            cleaned.append("")
    text = "\n".join(cleaned)
    return text.strip()

def extract_text(file, filename=None):
    name = filename or getattr(file, "name", None) or str(file) 
    lower_name = name.lower()

    if not (lower_name.endswith(".txt") or lower_name.endswith(".pdf")):
        raise ExtractionError("Unsupported file format. Please use a .txt or .pdf file.")

    try:
        data = read_bytes(file)
    except FileNotFoundError:
        raise ExtractionError(f"File not found: {name}")

    if lower_name.endswith(".pdf"):
        text = read_pdf(data)
    else:
        text = read_txt(data)

    text = clean_text(text)
    if not text:
        raise ExtractionError(
            "The document is empty or contains no extractable text "
        )
    return text

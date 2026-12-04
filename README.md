# AI-Document-Summarizer

A Streamlit app that uses Google Gemini to summarize PDF and TXT files.

## Features
- Short and detailed summaries
- Five key points
- Five questions with answers
- Error messages for unsupported or empty files and API problems

## Installation

You need Python and Git installed.

    a) Linux
        ```bash
        git clone https://github.com/X7RYQ/AI-Document-Summarizer.git
        cd AI-Document-Summarizer
        python3 -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
        cp .env.example .env
        ```

    b) Windows (Command Prompt)
        ```bat
        git clone https://github.com/X7RYQ/AI-Document-Summarizer.git
        cd AI-Document-Summarizer
        py -m venv venv
        venv\Scripts\activate
        pip install -r requirements.txt
        copy .env.example .env
        ```

### API key
Open the `.env` file and set `GEMINI_API_KEY` to your own Gemini API key from Google AI Studio.

## Run
With the virtual environment activated:
```bash
streamlit run app.py
```
Then upload a file. You can test with the documents in `sample_docs`.

## Files
- `app.py`: user interface
- `extractor.py`: reads text from PDF and TXT files
- `summarizer.py`: sends requests to Gemini

## Folders
- `sample_docs`: sample documents to use for testing purposes 
- `screenshots`: screenshots of each functions

import streamlit as st

from extractor import ExtractionError, extract_text
from summarizer import (
    SummarizerError,
    detailed_summary,
    generate_questions,
    is_too_long,
    key_points,
    short_summary,
)

st.title("AI Document Summarizer")
st.write("Upload a PDF or TXT file, then choose what you want the AI to do")

uploaded_file = st.file_uploader("Choose a file", type=["pdf", "txt"])

if uploaded_file is None:
    st.stop()  # nothing to do until a file is uploaded

try:
    text = extract_text(uploaded_file)
except ExtractionError as error:
    st.error(str(error))
    st.stop()
except Exception as error:  # any other problem while reading the file
    st.error(f"Could not read this file: {error}")
    st.stop()

st.success(f"File loaded ({len(text)} characters)")

if is_too_long(text):
    st.warning("This document is very long, so only the first part will be used")

if st.session_state.get("text") != text:  # a different document, so clear old results
    st.session_state.clear()
    st.session_state["text"] = text

def run_ai(name, ai_function):  # calls one AI function and saves its result
    try:
        with st.spinner("Thinking..."):
            st.session_state[name] = ai_function(text)
    except SummarizerError as error:
        st.error(str(error))

tab1, tab2, tab3, tab4 = st.tabs(
    ["Short summary", "Detailed summary", "Key points", "Questions"]
)

with tab1:
    if st.button("Generate short summary"):
        run_ai("short", short_summary)
    if "short" in st.session_state:
        st.write(st.session_state["short"])

with tab2:
    if st.button("Generate detailed summary"):
        run_ai("detailed", detailed_summary)
    if "detailed" in st.session_state:
        st.write(st.session_state["detailed"])

with tab3:
    if st.button("Find key points"):
        run_ai("points", key_points)
    if "points" in st.session_state:
        for number, point in enumerate(st.session_state["points"], start=1):
            st.write(f"{number}. {point}")

with tab4:
    if st.button("Generate questions"):
        run_ai("questions", generate_questions)
    if "questions" in st.session_state:
        for number, item in enumerate(st.session_state["questions"], start=1):
            st.subheader(f"Question {number}")
            st.write(item["question"])
            with st.expander("Show answer"):
                st.write(item["answer"])

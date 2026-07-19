

import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from text_extractor import extract_text_from_file

load_dotenv()

st.set_page_config(
    page_title="AI PDF/Text Summarizer",
    page_icon="📝",
    layout="centered",
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")


CHUNK_CHAR_LIMIT = 8000

LENGTH_OPTIONS = {
    "Short (2-3 sentences)": "in 2-3 concise sentences",
    "Medium (1 paragraph)": "in a single well-structured paragraph",
    "Long (detailed, multiple paragraphs)": "in detailed, multiple paragraphs covering all key points",
}

STYLE_OPTIONS = {
    "Prose": "as flowing prose",
    "Bullet points": "as a bulleted list of key points",
}


def chunk_text(text: str, limit: int = CHUNK_CHAR_LIMIT) -> list[str]:
    """Split text into chunks close to `limit` characters, breaking on paragraph boundaries where possible."""
    if len(text) <= limit:
        return [text]

    paragraphs = text.split("\n\n")
    chunks = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= limit:
            current += ("\n\n" if current else "") + para
        else:
            if current:
                chunks.append(current)
           
            while len(para) > limit:
                chunks.append(para[:limit])
                para = para[limit:]
            current = para

    if current:
        chunks.append(current)

    return chunks


def call_llm(client: Groq, system_prompt: str, user_content: str) -> str:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        temperature=0.3,
        max_tokens=1024,
    )
    return response.choices[0].message.content.strip()


def summarize_text(text: str, length_key: str, style_key: str) -> str:
    client = Groq(api_key=GROQ_API_KEY)

    length_instruction = LENGTH_OPTIONS[length_key]
    style_instruction = STYLE_OPTIONS[style_key]

    final_system_prompt = (
        "You are an expert summarizer. Summarize the given text "
        f"{length_instruction}, {style_instruction}. "
        "Be accurate, avoid adding information not present in the source, "
        "and do not include any preamble like 'Here is a summary'."
    )

    chunks = chunk_text(text)

    if len(chunks) == 1:
        return call_llm(client, final_system_prompt, chunks[0])

    
    map_system_prompt = (
        "Summarize the following section of a longer document in a detailed "
        "paragraph, preserving key facts, names, and figures. Do not add "
        "any preamble."
    )

    chunk_summaries = []
    progress = st.progress(0, text="Summarizing sections...")
    for i, chunk in enumerate(chunks):
        summary = call_llm(client, map_system_prompt, chunk)
        chunk_summaries.append(summary)
        progress.progress((i + 1) / (len(chunks) + 1), text=f"Summarized section {i + 1} of {len(chunks)}...")

    
    combined = "\n\n".join(chunk_summaries)
    progress.progress(1.0, text="Combining into final summary...")
    final_summary = call_llm(client, final_system_prompt, combined)
    progress.empty()

    return final_summary


def main():
    st.title("📝 AI PDF/Text Summarizer")
    st.caption(
        "Paste text or upload a PDF/DOCX/TXT file and get a clean summary, "
        "powered by Llama 3 via Groq."
    )

    if not GROQ_API_KEY:
        st.warning(
            "No GROQ_API_KEY found. Add it to a `.env` file "
            "(see `.env.example`) before summarizing."
        )

    tab_paste, tab_upload = st.tabs(["📋 Paste Text", "📤 Upload File"])

    source_text = ""

    with tab_paste:
        pasted = st.text_area("Paste your text here", height=250, key="pasted_text")
        if pasted:
            source_text = pasted

    with tab_upload:
        uploaded_file = st.file_uploader(
            "Upload a file", type=["pdf", "docx", "txt"], accept_multiple_files=False
        )
        if uploaded_file is not None:
            with st.spinner("Extracting text..."):
                extracted = extract_text_from_file(uploaded_file)
            if extracted.strip():
                source_text = extracted
                with st.expander("Show extracted text"):
                    st.text(extracted)
            else:
                st.error("Couldn't extract any text from this file.")

    col1, col2 = st.columns(2)
    with col1:
        length_key = st.selectbox("Summary length", list(LENGTH_OPTIONS.keys()), index=1)
    with col2:
        style_key = st.selectbox("Summary style", list(STYLE_OPTIONS.keys()), index=0)

    char_count = len(source_text)
    if source_text:
        st.caption(f"{char_count:,} characters ready to summarize.")

    if st.button("Summarize", type="primary", use_container_width=True):
        if not GROQ_API_KEY:
            st.error("Please set GROQ_API_KEY before summarizing.")
            return
        if not source_text.strip():
            st.error("Please paste some text or upload a file first.")
            return

        with st.spinner("Summarizing..."):
            try:
                summary = summarize_text(source_text, length_key, style_key)
            except Exception as e:
                st.error(f"Something went wrong: {e}")
                return

        st.markdown("### Summary")
        st.markdown(summary)

        st.download_button(
            "Download summary as .txt",
            data=summary,
            file_name="summary.txt",
            mime="text/plain",
        )


if __name__ == "__main__":
    main()

# 📝 AI PDF/Text Summarizer

A lightweight Streamlit app that summarizes text — pasted directly or
extracted from an uploaded PDF, DOCX, or TXT file — using Llama 3 via
the [Groq](https://groq.com) API.

Handles long documents automatically with a map-reduce approach:
splits the text into chunks, summarizes each chunk, then combines
those into one final summary in your chosen length and style.

## Features

- 📋 Paste text directly, or 📤 upload a PDF/DOCX/TXT file
- 🎚️ Choose summary length: short, medium, or long
- 🧾 Choose style: flowing prose or bullet points
- 📚 Automatically chunks and summarizes long documents (map-reduce)
- ⬇️ Download the summary as a `.txt` file
- ⚡ Fast inference via Groq's Llama 3 API

## Tech Stack

- **Frontend:** Streamlit
- **LLM:** Groq API (`llama-3.1-8b-instant`)
- **Parsing:** pypdf, docx2txt

## Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/<your-username>/pdf-text-summarizer.git
   cd pdf-text-summarizer
   ```

2. Create and activate a virtual environment:
   ```bash
   # Windows (PowerShell)
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Add your Groq API key:
   ```bash
   cp .env.example .env
   ```
   Then open `.env` and paste your key. Get a free one at
   [console.groq.com/keys](https://console.groq.com/keys).

5. Run the app:
   ```bash
   streamlit run app.py
   ```

6. Open the local URL Streamlit prints (usually `http://localhost:8501`).

## How it works

1. Text is either pasted directly or extracted from an uploaded file
   (`text_extractor.py`).
2. If the text is short enough, it's summarized in a single LLM call.
3. If it's long, it's split into chunks on paragraph boundaries. Each
   chunk is summarized individually (the "map" step), then all chunk
   summaries are combined and summarized once more into the final
   output in the requested length/style (the "reduce" step).

## Possible Extensions

- Summarize a URL/web article directly
- Support summarizing multiple files at once
- Add a "chat with the document" follow-up Q&A mode
- Swap Groq for OpenAI/Anthropic/local model via a config flag

## License

MIT — free to use, modify, and share.

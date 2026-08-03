# AI Resume Evaluator

Internee.pk task deliverable — a Flask web tool that reads an uploaded resume
(PDF or DOCX), sends it to an LLM through LangChain, and returns a score plus
editor-style margin notes.

## Stack
Python · Flask · LangChain · OpenAI-compatible API (OpenAI or OpenRouter) · PyPDF2 · python-docx

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env.local` and add your API key (OpenRouter or OpenAI).

Run it:

```bash
python app.py
```

Open http://127.0.0.1:5000
# Multi-Stage AI Study Pack Generator

A Python + Streamlit application that generates personalized study packs through a five-stage AI workflow powered by the Groq API.

## Workflow

1. **Planning Agent**: interprets the student profile and builds learning outcomes, topic sequence, and a realistic schedule.
2. **Content Generation Agent**: creates structured explanations, definitions, examples, and revision notes based on the plan.
3. **Assessment Agent**: creates flashcards, quiz questions, and answer keys aligned with the learning content.
4. **Review Agent**: checks alignment, clarity, completeness, internal consistency, and assessment quality.
5. **Refinement Agent**: applies valid review feedback and generates the final, self-contained study pack.

### Context passing

A shared student context object contains the topic, level, available time, language, learning style, uploaded notes, and extra instructions. Each stage receives this context plus the relevant outputs from earlier stages. This maintains continuity across the workflow.

### Error handling

- API key validation before starting.
- Each AI stage has bounded retries.
- Empty provider responses are treated as errors.
- A failed required stage stops the pipeline and displays the stage-specific error.
- The user can retry the workflow from the Streamlit interface.
- API keys are read from Streamlit Secrets or environment variables, never hard-coded.

## Features

- Student topic and level selection.
- Study duration and daily study-time selection.
- English, Simple English, Roman Urdu, and Urdu output choices.
- Learning-style preference.
- Optional PDF, DOCX, and TXT notes upload.
- Per-stage progress indicators and expandable outputs.
- Final Markdown study-pack download.

## Run locally

```bash
python -m venv .venv
```

Activate the environment, then:

```bash
pip install -r requirements.txt
```

Set the API key.

**Windows PowerShell**
```powershell
$env:GROQ_API_KEY="your-groq-api-key"
```

**macOS / Linux**
```bash
export GROQ_API_KEY="your-groq-api-key"
```

Start Streamlit:

```bash
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository.
2. Upload `app.py`, `requirements.txt`, and `README.md`.
3. Open https://share.streamlit.io/ and connect GitHub.
4. Select the repository, branch, and `app.py` as the main file.
5. Open **App settings → Secrets** and add:

```toml
GROQ_API_KEY = "your-groq-api-key"
# Optional:
GROQ_MODEL = "llama-3.3-70b-versatile"
```

6. Deploy the app.

Do not commit API keys to GitHub.

## Project structure

```text
ai-study-pack-generator/
├── app.py
├── requirements.txt
└── README.md
```

## Important notes

- The workflow uses sequential LLM stages, not autonomous agents with independent tools or long-term memory.
- Generated educational content should be checked against course materials before high-stakes exams.
- PDF text extraction may not work for scanned/image-only PDFs without OCR.
- Large notes are truncated to a bounded context size before being sent to the model.
- API usage and response limits depend on the Groq account and selected model.

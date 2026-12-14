# AI Study Pack Generator

A Python-based educational application that generates personalized study packs through a five-stage AI workflow powered by the Groq API and Streamlit.

The application adapts learning materials according to the student's topic, current knowledge level, available study time, preferred learning style, and language.

## Features

- Personalized learning plans and measurable learning outcomes.
- Structured educational content with explanations and examples.
- Flashcards, quizzes, and answer keys.
- Automated quality review and refinement.
- Support for Simple English, English, Roman Urdu, and Urdu.
- Optional PDF, DOCX, and TXT study-note uploads.
- Downloadable final study pack in Markdown format.
- Stage-by-stage progress tracking and error reporting.

## Five-Stage AI Workflow

1. **Planning Agent:** Analyzes the student's learning requirements and creates learning objectives, topic sequences, and a realistic study schedule.

2. **Content Generation Agent:** Produces structured educational explanations, definitions, examples, applications, and revision notes based on the learning plan.

3. **Assessment Agent:** Generates flashcards, quiz questions, multiple-choice questions, and answer keys aligned with the teaching content.

4. **Review Agent:** Evaluates the generated material for clarity, completeness, alignment, consistency, and assessment quality.

5. **Refinement Agent:** Uses the review feedback to improve the study pack and generate the final organized output.

### Workflow Architecture

The five stages execute sequentially. Each stage receives the shared student context and relevant outputs from previous stages, maintaining continuity throughout the generation process.

These are specialized LLM workflow stages rather than autonomous agents with independent tools or persistent memory.

## Technology Stack

- **Programming Language:** Python
- **Frontend:** Streamlit
- **AI Provider:** Groq API
- **AI Model:** `openai/gpt-oss-120b`
- **Document Processing:** pypdf, python-docx
- **Deployment:** Streamlit Community Cloud

## Project Structure

```text
ai-study-pack-generator/
│
├── app.py
├── requirements.txt
└── README.md
```

## Installation and Local Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-study-pack-generator
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Get an API key from [Groq Console](https://console.groq.com/).

**Windows PowerShell**
```powershell
$env:GROQ_API_KEY="your-groq-api-key"
```

**macOS / Linux**
```bash
export GROQ_API_KEY="your-groq-api-key"
```

Optional model configuration:

```bash
GROQ_MODEL="openai/gpt-oss-120b"
```

The application uses `openai/gpt-oss-120b` by default.

### 5. Run the application

```bash
streamlit run app.py
```

## Streamlit Community Cloud Deployment

1. Push the project files to a GitHub repository.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account.
4. Select your repository and branch.
5. Set `app.py` as the application entry point.
6. Open the application's settings and navigate to Secrets.
7. Add your Groq API key:

```toml
GROQ_API_KEY = "your-groq-api-key"
GROQ_MODEL = "openai/gpt-oss-120b"
```

8. Save the configuration and deploy.

**Security:** Never upload API keys or other private credentials to GitHub.

## Error Handling and API Considerations

- Validates the API key before starting the workflow.
- Uses bounded retries for failed AI requests.
- Detects empty AI responses.
- Displays stage-specific error messages.
- Stops the workflow if a required stage fails.
- Limits the amount of previous-stage text passed to the Review and Refinement Agents to help manage API token usage.
- API availability and token-per-minute limits depend on the Groq account and selected model.

## Supported File Formats

| Format | Extension |
|---|---|
| PDF | `.pdf` |
| Microsoft Word | `.docx` |
| Text | `.txt` |

PDF extraction uses text extraction and does not include OCR for scanned documents.

## Important Notes

- Generated educational material should be checked against official course materials before high-stakes examinations.
- Large source documents may be truncated before processing.
- The application requires an active Groq API key and internet connectivity.
- Model availability, rate limits, and usage restrictions are controlled by the AI provider.

## License

Add an appropriate open-source license if you intend to distribute this project publicly.

"""
Multi-Stage AI Study Pack Generator
Deployment: Streamlit Community Cloud
Provider: Groq API

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Required secret:
    GROQ_API_KEY = "your-groq-api-key"

Optional:
    GROQ_MODEL = "llama-3.3-70b-versatile"
"""

import os
import re
import time
from typing import Callable, Dict, List, Optional

import streamlit as st
from groq import Groq

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_RETRIES = 2


# ---------------------------------------------------------------------------
# Shared context and AI provider
# ---------------------------------------------------------------------------

def get_api_key() -> str:
    """Read API key from Streamlit Secrets first, then environment."""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""
    return key or os.getenv("GROQ_API_KEY", "")


def make_client() -> Groq:
    key = get_api_key()
    if not key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Add it under Streamlit Cloud → App settings → Secrets."
        )
    return Groq(api_key=key)


def call_ai(client: Groq, stage_name: str, system_prompt: str, user_prompt: str) -> str:
    """Call Groq with bounded retries and clear stage-specific errors."""
    last_error = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.35,
            )
            result = response.choices[0].message.content
            if not result or not result.strip():
                raise ValueError("The AI provider returned an empty response.")
            return result.strip()
        except Exception as exc:
            last_error = exc
            if attempt < MAX_RETRIES:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{stage_name} failed after {MAX_RETRIES + 1} attempts: {last_error}")


def build_student_context(
    topic: str,
    level: str,
    duration: str,
    hours_per_day: str,
    language: str,
    learning_style: str,
    notes: str,
    extra: str,
) -> Dict[str, str]:
    """Create the shared context object passed through every workflow stage."""
    return {
        "topic": topic.strip(),
        "level": level,
        "duration": duration,
        "hours_per_day": hours_per_day,
        "language": language,
        "learning_style": learning_style,
        "source_notes": notes[:30000] if notes else "",
        "extra_instructions": extra.strip() or "No additional instructions.",
    }


def context_summary(ctx: Dict[str, str]) -> str:
    return f"""
STUDENT PROFILE
- Topic: {ctx['topic']}
- Current level: {ctx['level']}
- Study duration: {ctx['duration']}
- Study time per day: {ctx['hours_per_day']}
- Output language: {ctx['language']}
- Preferred learning style: {ctx['learning_style']}
- Additional instructions: {ctx['extra_instructions']}

SOURCE MATERIAL
{ctx['source_notes'] or "No source notes supplied. Use reliable general knowledge."}
"""


# ---------------------------------------------------------------------------
# Workflow stages
# ---------------------------------------------------------------------------

def planning_agent(client: Groq, ctx: Dict[str, str]) -> str:
    prompt = f"""
{context_summary(ctx)}

Create the project plan for a personalized study pack about the student's topic.
Include:
1. A short learner-needs analysis.
2. 4-7 measurable learning outcomes.
3. A logical topic/subtopic sequence from foundational to advanced.
4. Recommended teaching approach for the selected learning style.
5. A realistic study schedule that respects the duration and daily study time.
6. Any assumptions or knowledge gaps that later stages should handle.

Do not write the full study pack yet. This is the plan that downstream stages
must follow. Use {ctx['language']}.
"""
    return call_ai(
        client,
        "Planning Agent",
        "You are an instructional designer. Plan learning experiences carefully and realistically.",
        prompt,
    )


def content_generation_agent(client: Groq, ctx: Dict[str, str], plan: str) -> str:
    prompt = f"""
{context_summary(ctx)}

APPROVED WORKFLOW PLAN
{plan}

Generate the instructional content by following the plan. Include:
- Clear topic overview and explanations in a logical order.
- Key concepts and definitions.
- Important facts, rules, formulas or syntax where relevant.
- At least 2 worked examples where the topic supports examples.
- Practical applications.
- Common misconceptions.
- A concise recap.

Match the student's level and learning style. Use accessible language.
If source notes are supplied, prioritize them and do not invent details about
their contents. Clearly label helpful additional context. Use {ctx['language']}.
Do not create the quiz or answer key in this stage.
"""
    return call_ai(
        client,
        "Content Generation Agent",
        "You are a subject tutor who creates accurate, structured educational material.",
        prompt,
    )


def assessment_agent(client: Groq, ctx: Dict[str, str], plan: str, content: str) -> str:
    prompt = f"""
{context_summary(ctx)}

LEARNING PLAN
{plan}

GENERATED TEACHING CONTENT
{content}

Create an assessment aligned with the learning outcomes and the supplied content.
Include:
1. At least 8 flashcards in Question / Answer format.
2. 10 quiz questions, mixing multiple-choice and short-answer questions.
3. Four options for every MCQ, clearly identify the correct option in the answer key.
4. A complete answer key with short explanations.
5. A simple self-assessment rubric: what the student should be able to do.

Questions must test the actual learning outcomes. Do not introduce concepts
that were never taught unless clearly marked as extension questions.
Use {ctx['language']}.
"""
    return call_ai(
        client,
        "Assessment Agent",
        "You are an assessment designer. Create fair, unambiguous questions and verified answer keys.",
        prompt,
    )


def context_text(ctx):
    """Convert the student context into readable text."""
    if isinstance(ctx, dict):
        return "\n".join(
            f"{key.replace('_', ' ').title()}: {value}"
            for key, value in ctx.items()
            if value is not None and value != ""
        )

    return str(ctx)


def review_agent(client, ctx, plan, content, assessment):

    # Limit the amount of previous output sent to the reviewer
    plan_short = plan[:3500]
    content_short = content[:8500]
    assessment_short = assessment[:6500]

    prompt = f"""
{context_text(ctx)[:1200]}

LEARNING PLAN:
{plan_short}

TEACHING CONTENT:
{content_short}

ASSESSMENT:
{assessment_short}

Review the study pack draft.

Check:
1. Alignment with learning objectives.
2. Content completeness and clarity.
3. Consistency between explanations and questions.
4. MCQ answer-key consistency.
5. Study schedule feasibility.
6. Missing or duplicated information.
7. Unsupported claims.

Return:
A. Overall status: PASS or NEEDS REVISION.
B. Specific issues identified.
C. Prioritized corrections.
D. Sections that are satisfactory.

Keep your review concise.
Do not rewrite the complete study pack.
"""

    return call_ai(
        client,
        "Review Agent",
        "You are an educational quality reviewer. "
        "Analyze the supplied material carefully and provide concise feedback.",
        prompt
    )


def refinement_agent(
    client: Groq,
    ctx: Dict[str, str],
    plan: str,
    content: str,
    assessment: str,
    review: str,
) -> str:
    prompt = f"""
{context_summary(ctx)}

LEARNING PLAN
{plan}

CONTENT DRAFT
{content}

ASSESSMENT DRAFT
{assessment}

REVIEW REPORT
{review}

Produce the final, corrected, complete study pack. Apply the review report's
valid corrections while preserving correct material. Resolve inconsistencies
between explanations, questions and answer key. Do not add unsupported facts.
If an issue cannot be verified, state the uncertainty rather than guessing.

Use these final sections:
1. Personalized learning plan and learning outcomes
2. Topic overview
3. Detailed study notes and key concepts
4. Worked examples (where relevant)
5. Important points to remember
6. Flashcards
7. Practice quiz
8. Answer key with explanations
9. Common mistakes
10. Revision timetable
11. Self-assessment checklist
12. Further learning suggestions

Use readable Markdown and {ctx['language']}. Make the output self-contained.
"""
    return call_ai(
        client,
        "Refinement Agent",
        "You are an expert editor and tutor. Deliver a coherent, polished final study pack.",
        prompt,
    )


# ---------------------------------------------------------------------------
# File extraction and orchestration
# ---------------------------------------------------------------------------

def extract_uploaded_notes(uploaded_file) -> str:
    if uploaded_file is None:
        return ""
    filename = uploaded_file.name.lower()
    if filename.endswith(".txt"):
        return uploaded_file.getvalue().decode("utf-8", errors="replace")
    if filename.endswith(".pdf"):
        from pypdf import PdfReader
        import io
        reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if filename.endswith(".docx"):
        from docx import Document
        import io
        doc = Document(io.BytesIO(uploaded_file.getvalue()))
        return "\n".join(p.text for p in doc.paragraphs)
    raise ValueError("Unsupported file type. Upload PDF, DOCX or TXT.")


def run_stage(label: str, fn: Callable, *args):
    """Run one stage, report status, and return output or a clear exception."""
    with st.status(f"{label} is working...", expanded=True) as status:
        try:
            result = fn(*args)
            status.update(label=f"{label}: completed", state="complete", expanded=False)
            return result
        except Exception as exc:
            status.update(label=f"{label}: failed", state="error", expanded=True)
            st.error(str(exc))
            raise


def run_workflow(ctx: Dict[str, str]) -> Dict[str, str]:
    """Orchestrate stages and pass each output to the next stage."""
    client = make_client()
    outputs: Dict[str, str] = {"shared_context": context_summary(ctx)}

    outputs["planning"] = run_stage("1/5 Planning Agent", planning_agent, client, ctx)
    outputs["content"] = run_stage(
        "2/5 Content Generation Agent", content_generation_agent,
        client, ctx, outputs["planning"]
    )
    outputs["assessment"] = run_stage(
        "3/5 Assessment Agent", assessment_agent,
        client, ctx, outputs["planning"], outputs["content"]
    )
    outputs["review"] = run_stage(
        "4/5 Review Agent", review_agent,
        client, ctx, outputs["planning"], outputs["content"], outputs["assessment"]
    )
    outputs["final"] = run_stage(
        "5/5 Refinement Agent", refinement_agent,
        client, ctx, outputs["planning"], outputs["content"],
        outputs["assessment"], outputs["review"]
    )
    return outputs


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(
        page_title="AI Study Pack Generator",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("📚 AI Study Pack Generator")
    st.write(
        "A multi-stage AI workflow that plans, teaches, assesses, reviews, "
        "and refines a personalized study pack."
    )

    with st.sidebar:
        st.header("Student profile")
        level = st.selectbox("Current knowledge level", ["Beginner", "Intermediate", "Advanced"])
        duration = st.selectbox(
            "Study duration", ["1 day", "3 days", "1 week", "2 weeks", "1 month", "Flexible"]
        )
        hours = st.selectbox(
            "Study time per day", ["30 minutes", "1 hour", "2 hours", "3 hours", "4+ hours"]
        )
        language = st.selectbox(
            "Output language", ["Simple English", "English", "Roman Urdu", "Urdu"]
        )
        learning_style = st.selectbox(
            "Preferred learning style",
            ["Balanced (reading + practice)", "Examples first", "Step-by-step explanations",
             "Exam-focused revision", "Practical / project-based"],
        )
        st.divider()
        st.caption(f"Model: {MODEL}")
        st.caption("Keep your API key private. Never paste it into the source code.")

    topic = st.text_input(
        "What do you want to study?",
        placeholder="For example: Python functions, Data Structures, Machine Learning",
    )
    uploaded = st.file_uploader(
        "Upload class notes (optional)", type=["pdf", "docx", "txt"]
    )
    extra = st.text_area(
        "Additional instructions (optional)",
        placeholder="For example: Focus on university exams and include simple examples.",
    )

    generate = st.button("Generate personalized study pack", type="primary", use_container_width=True)

    if generate:
        if not topic.strip():
            st.warning("Please enter a topic before generating the study pack.")
            return
        try:
            with st.spinner("Preparing your study context..."):
                notes = extract_uploaded_notes(uploaded)
                ctx = build_student_context(
                    topic, level, duration, hours, language, learning_style, notes, extra
                )
            st.session_state["workflow_context"] = ctx
            st.session_state["workflow_outputs"] = None
            outputs = run_workflow(ctx)
            st.session_state["workflow_outputs"] = outputs
            st.success("All five workflow stages completed successfully.")
        except Exception:
            st.error(
                "The workflow stopped because a required stage failed. "
                "Check the stage error above, then try again. Completed stages may be rerun."
            )

    outputs = st.session_state.get("workflow_outputs")
    if outputs:
        st.divider()
        st.subheader("Workflow results")
        stage_info = [
            ("Planning Agent", "planning"),
            ("Content Generation Agent", "content"),
            ("Assessment Agent", "assessment"),
            ("Review Agent", "review"),
            ("Refinement Agent", "final"),
        ]
        for label, key in stage_info:
            with st.expander(label, expanded=(key == "final")):
                st.markdown(outputs[key])

        st.subheader("Final study pack")
        st.markdown(outputs["final"])
        st.download_button(
            "⬇️ Download final study pack",
            data=outputs["final"],
            file_name="personalized_study_pack.md",
            mime="text/markdown",
            use_container_width=True,
        )

        with st.expander("View workflow context"):
            st.json({
                k: v for k, v in st.session_state.get("workflow_context", {}).items()
                if k != "source_notes"
            })


if __name__ == "__main__":
    main()

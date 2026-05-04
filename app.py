"""Startup-style Resume Analyzer MVP (Streamlit)."""

from __future__ import annotations

import logging

import streamlit as st

from utils.analyzer import AnalysisResult, analyze_resume
from utils.config import (
    APP_ICON,
    APP_LAYOUT,
    APP_TITLE,
    MAX_TEXT_PREVIEW_CHARS,
    MAX_UPLOAD_SIZE_MB,
    UITheme,
)
from utils.pdf_parser import PDFExtractionError, extract_text_from_pdf

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def inject_styles(theme: UITheme) -> None:
    """Inject small CSS theme used by the MVP UI."""
    st.markdown(
        f"""
        <style>
        .hero {{
            background: linear-gradient(120deg, {theme.hero_gradient_start} 0%, {theme.hero_gradient_end} 100%);
            padding: 1.4rem;
            border-radius: 14px;
            color: white;
            margin-bottom: 1rem;
        }}
        .pill {{
            display: inline-block;
            padding: 0.25rem 0.5rem;
            border-radius: 999px;
            margin: 0.2rem;
            font-size: 0.85rem;
        }}
        .skill-pill {{ background: {theme.skill_bg}; color: {theme.skill_fg}; }}
        .missing-pill {{ background: {theme.missing_bg}; color: {theme.missing_fg}; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_pills(values: list[str], css_class: str) -> None:
    """Render compact keyword pills."""
    if not values:
        return
    pills = "".join([f'<span class="pill {css_class}">{value}</span>' for value in values])
    st.markdown(pills, unsafe_allow_html=True)


def render_results(result: AnalysisResult, resume_text: str) -> None:
    """Render metrics and feedback blocks."""
    score_col, jd_col, skill_col = st.columns(3)
    with score_col:
        st.metric("Resume Score", f"{result.score}/100")
    with jd_col:
        st.metric("JD Match Score", f"{result.jd_match_score}/100" if result.jd_match_score is not None else "N/A")
    with skill_col:
        st.metric("Detected Skills", len(result.detected_skills))

    st.markdown("### Detected Skills")
    if result.detected_skills:
        render_pills(result.detected_skills, "skill-pill")
    else:
        st.info("No known skills detected. Consider adding a dedicated skills section.")

    st.markdown("### Missing Skills (From Job Description)")
    if result.missing_skills:
        render_pills(result.missing_skills, "missing-pill")
    else:
        st.info("No missing skills identified, or no job description provided.")

    st.markdown("### Suggestions For Improvement")
    for item in result.feedback:
        st.markdown(f"- {item}")

    with st.expander("Extracted Resume Text Preview"):
        preview = resume_text[:MAX_TEXT_PREVIEW_CHARS]
        st.write(preview + ("..." if len(resume_text) > MAX_TEXT_PREVIEW_CHARS else ""))


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout=APP_LAYOUT)
    inject_styles(UITheme())

    st.markdown(
        """
        <div class="hero">
            <h2 style="margin:0;">Resume Radar</h2>
            <p style="margin:0.4rem 0 0 0;">Upload a resume, compare it to a job description, and get actionable AI-style feedback.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1, 1])
    with left:
        st.markdown("### 1) Upload Resume")
        uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    with right:
        st.markdown("### 2) Paste Job Description (Optional)")
        jd_text = st.text_area(
            "Job Description",
            height=220,
            placeholder="Paste the target job description here for keyword comparison...",
        )

    if st.button("Analyze Resume", type="primary", use_container_width=True):
        if not uploaded_file:
            st.error("Please upload a PDF resume first.")
            return

        if uploaded_file.size and uploaded_file.size > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
            st.error(f"File is too large. Please upload a PDF under {MAX_UPLOAD_SIZE_MB}MB.")
            return

        try:
            with st.spinner("Parsing and analyzing your resume..."):
                resume_bytes = uploaded_file.read()
                resume_text = extract_text_from_pdf(resume_bytes)
                result = analyze_resume(resume_text, jd_text)
        except PDFExtractionError as exc:
            st.error(str(exc))
            return
        except Exception as exc:  # defensive UI guard
            logger.exception("Unexpected analysis failure")
            st.error(f"Unexpected error during analysis: {exc}")
            return

        st.success("Analysis complete")
        render_results(result, resume_text)

    st.caption("MVP note: This tool provides heuristic guidance and should be combined with human review.")


if __name__ == "__main__":
    main()

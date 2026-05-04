"""Core NLP-style analysis utilities for resume analyzer MVP."""

from __future__ import annotations

import re
from dataclasses import dataclass

from utils.config import (
    ACTION_VERBS,
    ACTION_WEIGHT,
    IMPACT_WEIGHT,
    MAX_ACTION_VERBS_COUNTED,
    MAX_MISSING_SKILL_PENALTY,
    MAX_QUANT_HITS_COUNTED,
    MAX_SKILLS_COUNTED,
    MIN_SKILLS_FOR_STRONG_RESUME,
    MISSING_SKILL_PENALTY_PER_ITEM,
    SECTION_HINTS,
    SKILL_KEYWORDS,
    SKILL_WEIGHT,
    STOP_WORDS,
    STRUCTURE_WEIGHT,
)

WORD_BOUNDARY_TEMPLATE = r"(?<!\w){term}(?!\w)"
KEYWORD_TOKEN_REGEX = re.compile(r"[a-zA-Z][a-zA-Z+/#.-]{2,}")
QUANT_IMPACT_REGEX = re.compile(
    r"(\d+%|\$\d+[kKmM]?|\d+\+|\d+\s?(users|customers|projects|teams|months|years))"
)


@dataclass(frozen=True)
class AnalysisResult:
    detected_skills: list[str]
    missing_skills: list[str]
    score: int
    feedback: list[str]
    jd_match_score: int | None


def normalize_text(text: str) -> str:
    """Normalize text casing and whitespace for consistent downstream matching."""
    return re.sub(r"\s+", " ", text.lower()).strip()


def _contains_term(source: str, term: str) -> bool:
    """Regex-safe boundary check for single and multi-word terms."""
    pattern = WORD_BOUNDARY_TEMPLATE.format(term=re.escape(term))
    return re.search(pattern, source) is not None


def detect_skills(text: str, skill_set: set[str] | None = None) -> list[str]:
    """Detect known skills using phrase-aware keyword matching."""
    source = normalize_text(text)
    skills = skill_set or SKILL_KEYWORDS
    return [skill for skill in sorted(skills) if _contains_term(source, skill)]


def extract_keywords(text: str, min_len: int = 3) -> set[str]:
    """Lightweight keyword extraction when no heavyweight NLP model is configured."""
    tokens = KEYWORD_TOKEN_REGEX.findall(normalize_text(text))
    return {token for token in tokens if len(token) >= min_len and token not in STOP_WORDS}


def compare_with_job_description(resume_text: str, jd_text: str) -> tuple[list[str], int]:
    """Compute missing skills and weighted match score between resume and job description."""
    resume_skills = set(detect_skills(resume_text))
    jd_skills = set(detect_skills(jd_text))

    resume_keywords = extract_keywords(resume_text)
    jd_keywords = extract_keywords(jd_text)

    missing_skills = sorted(jd_skills - resume_skills)
    if not jd_keywords:
        return missing_skills, 0

    keyword_overlap = len(resume_keywords & jd_keywords) / max(len(jd_keywords), 1)
    skill_overlap = len(resume_skills & jd_skills) / max(len(jd_skills), 1) if jd_skills else 0

    score = int(round((0.65 * skill_overlap + 0.35 * keyword_overlap) * 100))
    return missing_skills, max(0, min(score, 100))


def score_resume(resume_text: str, detected_skills: list[str], missing_skills: list[str]) -> int:
    """Heuristic scoring system tuned for ATS-style resume quality checks."""
    text_lower = normalize_text(resume_text)

    skill_points = min(len(detected_skills), MAX_SKILLS_COUNTED) / MAX_SKILLS_COUNTED * SKILL_WEIGHT

    verbs_found = sum(1 for verb in ACTION_VERBS if _contains_term(text_lower, verb))
    action_points = min(verbs_found, MAX_ACTION_VERBS_COUNTED) / MAX_ACTION_VERBS_COUNTED * ACTION_WEIGHT

    quant_hits = len(QUANT_IMPACT_REGEX.findall(text_lower))
    impact_points = min(quant_hits, MAX_QUANT_HITS_COUNTED) / MAX_QUANT_HITS_COUNTED * IMPACT_WEIGHT

    sections_found = sum(1 for section in SECTION_HINTS if section in text_lower)
    structure_points = min(sections_found, len(SECTION_HINTS)) / len(SECTION_HINTS) * STRUCTURE_WEIGHT

    penalty = min(
        len(missing_skills) * MISSING_SKILL_PENALTY_PER_ITEM,
        MAX_MISSING_SKILL_PENALTY,
    )

    total = skill_points + action_points + impact_points + structure_points - penalty
    return int(max(0, min(round(total), 100)))


def build_feedback(
    detected_skills: list[str],
    missing_skills: list[str],
    score: int,
    jd_match_score: int | None,
) -> list[str]:
    """Generate concise, high-signal feedback for iterative resume improvements."""
    feedback: list[str] = []

    if score >= 80:
        feedback.append("Strong resume foundation. Your profile is already competitive.")
    elif score >= 60:
        feedback.append("Solid base, but a few targeted edits can meaningfully raise interview odds.")
    else:
        feedback.append("Resume needs focused improvement to better match recruiter and ATS expectations.")

    if len(detected_skills) < MIN_SKILLS_FOR_STRONG_RESUME:
        feedback.append("Add a clearer skills section with tools, languages, and frameworks relevant to your target role.")

    if missing_skills:
        preview = ", ".join(missing_skills[:8])
        feedback.append(f"Consider adding evidence for missing target skills: {preview}.")

    feedback.append("Strengthen bullet points with action + impact format (e.g., 'Built X, improving Y by Z%').")
    feedback.append("Prioritize measurable outcomes (%, revenue, time saved, users impacted) across experience bullets.")

    if jd_match_score is not None:
        feedback.append(f"Job-description match is {jd_match_score}/100. Tailor wording to mirror the role's core requirements.")

    return feedback


def analyze_resume(resume_text: str, job_description: str | None = None) -> AnalysisResult:
    """Perform end-to-end resume analysis and return structured output for UI/API layers."""
    detected = detect_skills(resume_text)

    missing: list[str] = []
    jd_match_score: int | None = None
    if job_description and job_description.strip():
        missing, jd_match_score = compare_with_job_description(resume_text, job_description)

    score = score_resume(resume_text, detected, missing)
    feedback = build_feedback(detected, missing, score, jd_match_score)

    return AnalysisResult(
        detected_skills=detected,
        missing_skills=missing,
        score=score,
        feedback=feedback,
        jd_match_score=jd_match_score,
    )

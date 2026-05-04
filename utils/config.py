"""Central app configuration and analysis constants."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

APP_TITLE: Final[str] = "Resume Radar | AI Resume Analyzer"
APP_ICON: Final[str] = "📄"
APP_LAYOUT: Final[str] = "wide"
MAX_TEXT_PREVIEW_CHARS: Final[int] = 4000
MAX_UPLOAD_SIZE_MB: Final[int] = 5

# Scoring weights (must sum to 100 for interpretability).
SKILL_WEIGHT: Final[int] = 40
ACTION_WEIGHT: Final[int] = 20
IMPACT_WEIGHT: Final[int] = 20
STRUCTURE_WEIGHT: Final[int] = 20

# Operational thresholds.
MIN_SKILLS_FOR_STRONG_RESUME: Final[int] = 8
MAX_SKILLS_COUNTED: Final[int] = 12
MAX_ACTION_VERBS_COUNTED: Final[int] = 8
MAX_QUANT_HITS_COUNTED: Final[int] = 6
MAX_MISSING_SKILL_PENALTY: Final[int] = 12
MISSING_SKILL_PENALTY_PER_ITEM: Final[int] = 2

SKILL_KEYWORDS: Final[set[str]] = {
    "python", "java", "javascript", "typescript", "sql", "nosql", "aws", "gcp", "azure",
    "docker", "kubernetes", "flask", "django", "fastapi", "streamlit", "react", "node",
    "git", "ci/cd", "machine learning", "deep learning", "nlp", "data analysis", "pandas",
    "numpy", "scikit-learn", "pytorch", "tensorflow", "communication", "leadership",
    "problem solving", "agile", "rest api", "microservices", "testing",
}

SECTION_HINTS: Final[list[str]] = [
    "experience",
    "projects",
    "education",
    "skills",
    "summary",
    "certifications",
]

ACTION_VERBS: Final[set[str]] = {
    "built", "developed", "implemented", "designed", "led", "optimized",
    "improved", "deployed", "automated", "created", "managed", "delivered",
}

STOP_WORDS: Final[set[str]] = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were", "you", "your",
    "our", "have", "has", "will", "into", "about", "role", "team", "years", "year",
}


@dataclass(frozen=True)
class UITheme:
    """Simple styling container to avoid hard-coded CSS fragments across files."""

    hero_gradient_start: str = "#0ea5e9"
    hero_gradient_end: str = "#22c55e"
    border_color: str = "#e5e7eb"
    skill_bg: str = "#dcfce7"
    skill_fg: str = "#166534"
    missing_bg: str = "#fee2e2"
    missing_fg: str = "#991b1b"

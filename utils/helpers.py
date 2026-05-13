import json
import os
from pathlib import Path


def load_sample(filename: str) -> str:
    """Load a sample input file from the sample_inputs directory."""
    base = Path(__file__).parent.parent / "sample_inputs"
    path = base / filename
    if not path.exists():
        raise FileNotFoundError(f"Sample file not found: {path}")
    return path.read_text(encoding="utf-8")


def get_api_key() -> str:
    """Return the Anthropic API key from environment, raising clearly if missing."""
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY is not set. "
            "Copy .env.example to .env and add your key, or set the environment variable directly."
        )
    return key


def get_model() -> str:
    """Return the model name from environment with a sensible default."""
    return os.getenv("MODEL_NAME", "claude-sonnet-4-6").strip()


def format_fit_score_label(score: int) -> str:
    """Return a human-readable label for a fit score."""
    if score >= 90:
        return "Excellent Fit"
    if score >= 75:
        return "Strong Fit"
    if score >= 60:
        return "Good Fit"
    if score >= 45:
        return "Moderate Fit"
    if score >= 30:
        return "Stretch Role"
    return "Poor Fit"


def fit_score_color(score: int) -> str:
    """Return a CSS-compatible hex colour for a fit score."""
    if score >= 75:
        return "#2ecc71"
    if score >= 55:
        return "#f39c12"
    return "#e74c3c"


def pretty_json(data: dict) -> str:
    """Return a nicely formatted JSON string."""
    return json.dumps(data, indent=2, ensure_ascii=False)


def truncate(text: str, max_chars: int = 300) -> str:
    """Truncate long strings for display."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"

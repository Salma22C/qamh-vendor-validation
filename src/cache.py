
import hashlib
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_ROOT / "out" / "cache"


def generate_cache_key(
    document_text: str,
    prompt_version: str,
    model: str
) -> str:
    """Generate a unique key for a document and extraction configuration."""

    content = f"{document_text}|{prompt_version}|{model}"

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def load_cached_extraction(cache_key: str):
    """Load a cached extraction. Return None if no cache exists."""

    cache_file = CACHE_DIR / f"{cache_key}.json"

    if not cache_file.exists():
        return None

    with open(cache_file, "r", encoding="utf-8") as file:
        return json.load(file)


def save_cached_extraction(cache_key: str, extraction: dict):
    """Save an extraction result as JSON."""

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    cache_file = CACHE_DIR / f"{cache_key}.json"

    with open(cache_file, "w", encoding="utf-8") as file:
        json.dump(extraction, file, ensure_ascii=False, indent=4)

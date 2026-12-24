
from pathlib import Path
from textwrap import dedent

from src.schema import SupplierExtraction
from src.llm_client import generate_response, MODEL
from src.cache import (
    generate_cache_key,
    load_cached_extraction,
    save_cached_extraction,
)


PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "extract_v2.txt"
)

PROMPT_VERSION = "extract_v2_rev2"


def load_extraction_prompt():
    """Read and return the extraction prompt."""
    return PROMPT_PATH.read_text(encoding="utf-8")


def extract_supplier_information(
    document_text: str,
    registration_id: str
):
    """Extract supplier information using Gemini, Pydantic, and caching."""

    prompt = load_extraction_prompt()

    cache_key = generate_cache_key(
        document_text=document_text,
        prompt_version=PROMPT_VERSION,
        model=MODEL
    )
    # print("Generated cache key:", cache_key)
    # print("Cache file exists:", (Path(__file__).resolve().parent.parent / "out" / "cache" / f"{cache_key}.json").exists())

    # Check the cache before making an API request.
    cached_data = load_cached_extraction(cache_key)

    if cached_data is not None:
        supplier = SupplierExtraction.model_validate(cached_data)

        usage_data = {
            "input_tokens": 0,
            "output_tokens": 0,
            "thinking_tokens": 0
        }

        cost_data = {
            "cost_usd": 0,
            "cost_egp": 0
        }

        return supplier, usage_data, cost_data

    full_prompt = dedent(f"""
        {prompt}

        SUPPLIER REGISTRATION DOCUMENT:
        {document_text}
    """).strip()

    response_text, usage_data, cost_data = generate_response(
        prompt=full_prompt,
        registration_id=registration_id,
        step="extraction",
        response_schema=SupplierExtraction
    )

    supplier = SupplierExtraction.model_validate_json(response_text)

    # Save only successfully validated extraction results.
    save_cached_extraction(
        cache_key=cache_key,
        extraction=supplier.model_dump(mode="json")
    )

    return supplier, usage_data, cost_data


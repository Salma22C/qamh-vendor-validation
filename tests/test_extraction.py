
from src.extractor import load_extraction_prompt, PROMPT_VERSION, PROMPT_PATH


def test_prompt_version_is_v2():
    assert PROMPT_VERSION == "extract_v2_rev2"


def test_extraction_prompt_file_exists():
    assert PROMPT_PATH.exists()


def test_extraction_prompt_contains_new_rules():
    prompt = load_extraction_prompt()

    assert "Explicit corrections" in prompt
    assert "Category inference" in prompt
    assert "Address parsing" in prompt


def test_extraction_prompt_does_not_make_decisions():
    prompt = load_extraction_prompt()

    assert "You must not approve or reject suppliers." in prompt

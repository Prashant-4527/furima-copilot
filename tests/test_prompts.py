import pytest

from msla.prompts import PROMPT_DIR, Prompt, load_prompt
from msla.schemas import ItemFacts


def test_render_fills_placeholders_and_keeps_json_braces():
    prompt = Prompt("p", "v1", 'N={n} example: {"a": 1}')
    assert prompt.render(n=3) == 'N=3 example: {"a": 1}'


def test_sha_changes_when_text_changes():
    assert Prompt("p", "v1", "a").sha != Prompt("p", "v1", "b").sha
    assert Prompt("p", "v1", "a").sha == Prompt("p", "v2", "a").sha


def test_ref_names_the_prompt_and_its_fingerprint():
    prompt = load_prompt("extract_facts", "v1")
    assert prompt.ref == f"extract_facts/v1@{prompt.sha}"


@pytest.mark.parametrize("version", ["v1", "v2"])
def test_every_prompt_file_has_its_placeholders(version):
    text = load_prompt("extract_facts", version).text
    assert "{schema}" in text


def test_the_example_inside_v2_is_valid_item_facts():
    text = load_prompt("extract_facts", "v2").text
    example = text.split("no visible brand):", 1)[1]
    ItemFacts.model_validate_json(example)  # raises if our own example breaks our rules


def test_prompt_dir_exists():
    assert (PROMPT_DIR / "extract_facts" / "v1.md").is_file()

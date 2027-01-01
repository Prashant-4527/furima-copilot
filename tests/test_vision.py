import json

import pytest
from helpers import good_facts

from msla.prompts import load_prompt
from msla.results import LLMResult, Usage
from msla.vision import MAX_PHOTOS, extract_facts


class FakeClient:
    """Stands in for any LLMClient: returns canned text and records how it was called."""

    def __init__(self, text, finish_reason="stop"):
        self.text = text
        self.finish_reason = finish_reason
        self.calls = []

    def generate(
        self,
        prompt,
        *,
        images=None,
        temperature=0.0,
        max_tokens=None,
        num_ctx=None,
        json_schema=None,
    ):
        self.calls.append(
            {"prompt": prompt, "json_schema": json_schema, "images": images}
        )
        usage = Usage(10, 5, 1.0, 0.1, 0.2, 0.5)
        return LLMResult(self.text, "fake", self.finish_reason, usage)


def test_valid_json_is_parsed():
    out = extract_facts(FakeClient(json.dumps(good_facts())), ["a.jpg"])
    assert out.ok
    assert out.facts.category.value == "wallet"
    assert out.error is None


def test_code_fence_is_stripped():
    fenced = "```json\n" + json.dumps(good_facts()) + "\n```"
    assert extract_facts(FakeClient(fenced), ["a.jpg"]).ok


def test_not_json_is_a_failure_with_a_reason():
    out = extract_facts(FakeClient("Sure! Here is the listing: ..."), ["a.jpg"])
    assert not out.ok
    assert "(root)" in out.error


def test_rule_violation_names_the_field():
    bad = good_facts()
    bad["brand"] = {"value": "Nike", "confidence": 0.9, "evidence": None}
    out = extract_facts(FakeClient(json.dumps(bad)), ["a.jpg"])
    assert not out.ok
    assert "brand" in out.error
    assert "needs evidence" in out.error


def test_cut_off_output_is_reported_as_truncated():
    out = extract_facts(
        FakeClient('{"category": {"val', finish_reason="length"), ["a.jpg"]
    )
    assert not out.ok
    assert out.error.startswith("truncated")


def test_schema_is_sent_only_when_constrained():
    fake = FakeClient(json.dumps(good_facts()))
    extract_facts(fake, ["a.jpg"], constrained=True)
    extract_facts(fake, ["a.jpg"], constrained=False)
    assert fake.calls[0]["json_schema"] is not None
    assert fake.calls[1]["json_schema"] is None
    # The prompt shows the schema text in both modes.
    assert '"additionalProperties"' in fake.calls[1]["prompt"]


def test_prompt_is_rendered_with_photo_count_and_reported():
    fake = FakeClient(json.dumps(good_facts()))
    out = extract_facts(
        fake, ["a.jpg", "b.jpg"], prompt=load_prompt("extract_facts", "v2")
    )
    assert "2 photo(s)" in fake.calls[0]["prompt"]
    assert out.prompt_ref.startswith("extract_facts/v2@")


@pytest.mark.parametrize("count", [0, MAX_PHOTOS + 1])
def test_wrong_number_of_photos_is_refused(count):
    with pytest.raises(ValueError):
        extract_facts(FakeClient("{}"), ["a.jpg"] * count)

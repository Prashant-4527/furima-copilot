import pytest
from helpers import attr, good_facts
from pydantic import ValidationError

from msla.schemas import ItemFacts


def test_good_facts_parse():
    facts = ItemFacts.model_validate(good_facts())
    assert facts.brand.value is None
    assert facts.condition == "good"


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"brand": attr("Nike", 0.9, None)}, "needs evidence"),
        ({"brand": attr(None, 0.7, None)}, "confidence must be 0"),
        ({"colour": attr("Unknown", 0.5, "seen")}, "use null"),
        ({"condition": "mint"}, "Input should be"),
        ({"condition_confidence": 1.5}, "less than or equal to 1"),
        ({"defects": ["x"] * 11}, "at most 10"),
        ({"surprise": 1}, "Extra inputs"),
        ({"condition": "new"}, "defects were listed"),
        ({"condition": None, "condition_confidence": 0.4}, "must be 0"),
    ],
)
def test_bad_facts_are_rejected(change, reason):
    with pytest.raises(ValidationError) as err:
        ItemFacts.model_validate({**good_facts(), **change})
    assert reason in str(err.value)


def test_schema_requires_every_field_and_forbids_extras():
    schema = ItemFacts.model_json_schema()
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(ItemFacts.model_fields)

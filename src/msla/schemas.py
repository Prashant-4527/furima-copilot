"""The typed contract between the vision model and the rest of the program."""

from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Our six condition levels, matched to Mercari Japan's scale as I know it. Check the exact
# wording on Mercari's seller help page before v0.5:
# 新品、未使用 / 未使用に近い / 目立った傷や汚れなし / やや傷や汚れあり / 傷や汚れあり / 全体的に状態が悪い
Condition = Literal["new", "like_new", "good", "fair", "worn", "poor"]

# Small models often write the word instead of using null. We reject it in code.
UNKNOWN_WORDS = {"", "unknown", "n/a", "none", "null", "不明"}


class Attribute(BaseModel):
    """One claim about the item: the value, how sure the model is, and what it saw."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    value: str | None = Field(
        description="The value, or null if the photos do not show it"
    )
    confidence: float = Field(ge=0, le=1, description="0 = a guess, 1 = certain")
    evidence: str | None = Field(
        description="What in the photos shows this, for example the text printed on the tag"
    )

    @model_validator(mode="after")
    def _check_unknown_and_evidence(self) -> Self:
        if self.value is None:
            if self.confidence > 0:
                raise ValueError("value is null, so confidence must be 0")
            return self
        if self.value.casefold() in UNKNOWN_WORDS:
            raise ValueError("use null for unknown, not the word 'unknown'")
        if not self.evidence:
            raise ValueError("a value needs evidence from the photos")
        return self


class ItemFacts(BaseModel):
    """Everything we ask the vision model to read off the photos."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    category: Attribute
    brand: Attribute
    colour: Attribute
    material: Attribute
    size: Attribute
    condition: Condition | None = Field(
        description="Overall condition on our six-level scale, or null if unclear"
    )
    condition_confidence: float = Field(ge=0, le=1)
    defects: list[str] = Field(
        max_length=10,
        description="Visible flaws, one short phrase each; empty list if none",
    )

    @model_validator(mode="after")
    def _check_condition(self) -> Self:
        if self.condition is None and self.condition_confidence > 0:
            raise ValueError("condition is null, so condition_confidence must be 0")
        if self.condition in ("new", "like_new") and self.defects:
            raise ValueError("condition is new or like_new but defects were listed")
        return self

"""Photos in, typed ItemFacts out. Version 0: one prompt, with or without schema constraint."""

import json
from dataclasses import dataclass

from pydantic import ValidationError

from msla.client import LLMClient
from msla.prompts import Prompt, load_prompt
from msla.results import LLMResult
from msla.schemas import ItemFacts

MAX_PHOTOS = 4
DEFAULT_PROMPT = ("extract_facts", "v2")


@dataclass(frozen=True, slots=True)
class Extraction:
    """One attempt: the parsed facts (or None), the raw model result, and why it failed."""

    facts: ItemFacts | None
    result: LLMResult
    error: str | None = None
    prompt_ref: str = ""

    @property
    def ok(self) -> bool:
        return self.facts is not None


def extract_facts(
    client: LLMClient,
    images: list[str],
    *,
    prompt: Prompt | None = None,
    constrained: bool = True,
    max_tokens: int = 1024,
    num_ctx: int | None = None,
) -> Extraction:
    if not 1 <= len(images) <= MAX_PHOTOS:
        raise ValueError(f"expected 1 to {MAX_PHOTOS} photos, got {len(images)}")
    prompt = prompt or load_prompt(*DEFAULT_PROMPT)
    schema = ItemFacts.model_json_schema()
    text = prompt.render(
        schema=json.dumps(schema, ensure_ascii=False), photo_count=len(images)
    )
    result = client.generate(
        text,
        images=images,
        temperature=0.0,
        max_tokens=max_tokens,
        num_ctx=num_ctx,
        json_schema=schema if constrained else None,
    )
    if result.truncated:
        error = "truncated: hit max_tokens before the JSON was complete"
        return Extraction(None, result, error, prompt.ref)
    try:
        facts = ItemFacts.model_validate_json(_strip_code_fence(result.text))
    except ValidationError as exc:
        return Extraction(None, result, _summarise(exc), prompt.ref)
    return Extraction(facts, result, None, prompt.ref)


def _strip_code_fence(text: str) -> str:
    """Remove a ```json ... ``` wrapper, which models add when asked for JSON in the prompt."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def _summarise(exc: ValidationError) -> str:
    return "; ".join(
        f"{'.'.join(str(part) for part in err['loc']) or '(root)'}: {err['msg']}"
        for err in exc.errors()
    )

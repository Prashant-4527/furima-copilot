"""Photos in, typed ItemFacts out. Version 0: one prompt, with or without schema constraint."""

import json
from dataclasses import dataclass

from pydantic import ValidationError

from msla.llm.client import LLMClient
from msla.llm.results import LLMResult
from msla.schemas import ItemFacts

PROMPT = """You are helping a Mercari seller list one item. Look only at the photos.
Fill in the facts below. Use null for anything you cannot see, and never guess a brand or size.
For every value, quote the evidence you can see (for example the text on the tag) and give a confidence from 0 to 1.
Return only JSON that matches this schema:
{schema}"""


@dataclass(frozen=True, slots=True)
class Extraction:
    """One attempt: the parsed facts (or None), the raw model result, and why it failed."""

    facts: ItemFacts | None
    result: LLMResult
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.facts is not None


def extract_facts(
    client: LLMClient,
    images: list[str],
    *,
    constrained: bool = True,
    max_tokens: int = 1024,
) -> Extraction:
    schema = ItemFacts.model_json_schema()
    prompt = PROMPT.format(schema=json.dumps(schema, ensure_ascii=False))
    result = client.generate(
        prompt,
        images=images,
        temperature=0.0,
        max_tokens=max_tokens,
        json_schema=schema if constrained else None,
    )
    if result.truncated:
        return Extraction(
            None, result, "truncated: hit max_tokens before the JSON was complete"
        )
    try:
        facts = ItemFacts.model_validate_json(_strip_code_fence(result.text))
    except ValidationError as exc:
        return Extraction(None, result, _summarise(exc))
    return Extraction(facts, result)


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

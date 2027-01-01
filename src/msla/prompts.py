"""Prompts live in versioned files, so a change is a reviewable diff."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

PROMPT_DIR = Path(__file__).parent / "prompt_files"


@dataclass(frozen=True, slots=True)
class Prompt:
    name: str
    version: str
    text: str

    @property
    def sha(self) -> str:
        """Short fingerprint of the exact text, so a result can name the prompt it used."""
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()[:8]

    @property
    def ref(self) -> str:
        return f"{self.name}/{self.version}@{self.sha}"

    def render(self, **values: object) -> str:
        """Fill {placeholders}. We replace by name instead of str.format, because the
        prompt may contain JSON examples whose braces format() would try to read."""
        text = self.text
        for key, value in values.items():
            text = text.replace("{" + key + "}", str(value))
        return text


def load_prompt(name: str, version: str, root: Path = PROMPT_DIR) -> Prompt:
    path = root / name / f"{version}.md"
    return Prompt(name, version, path.read_text(encoding="utf-8"))

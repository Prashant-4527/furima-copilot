"""Experiment: what does one photo cost in tokens at each size, and is the tag still readable?"""

import json
import sys
from pathlib import Path

import pandas as pd
from PIL import Image

from msla.client import OllamaClient
from msla.images import resize_copy
from msla.prompts import load_prompt
from msla.schemas import ItemFacts

MODEL = "qwen3-vl:4b-instruct"
SIZES = (256, 384, 512, 768, 1024, 1536)
OUT_DIR = Path("runs/image_cost")
CONTEXT = 4096  # Ollama's default window on this GPU
OUTPUT_RESERVE = 600  # room we keep free for the JSON answer
READ_PROMPT = (
    "Read every piece of text printed on the tag, label or logo. "
    "Copy it exactly. If there is none, say NONE."
)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: uv run python experiments\\image_cost.py PATH_TO_PHOTO")
    photo = Path(sys.argv[1])

    client = OllamaClient(MODEL)
    client.generate("warm up", max_tokens=1)
    empty = client.generate("Say OK.", max_tokens=1).usage.prompt_tokens

    schema = json.dumps(ItemFacts.model_json_schema(), ensure_ascii=False)
    prompt_text = load_prompt("extract_facts", "v2").render(
        schema=schema, photo_count=1
    )
    text_tokens = client.generate(prompt_text, max_tokens=1).usage.prompt_tokens
    print(
        f"text only: 'Say OK.' = {empty} tokens, our v2 prompt = {text_tokens} tokens"
    )

    rows = []
    for side in SIZES:
        small = resize_copy(photo, OUT_DIR / str(side), side)
        with Image.open(small) as img:
            width, height = img.size
        count = client.generate(
            "Describe the photo in one word.", images=[str(small)], max_tokens=1
        )
        read = client.generate(READ_PROMPT, images=[str(small)], max_tokens=120)
        image_tokens = count.usage.prompt_tokens - empty
        rows.append(
            {
                "long_side": side,
                "size": f"{width}x{height}",
                "image_tokens": image_tokens,
                "photos_that_fit": (CONTEXT - text_tokens - OUTPUT_RESERVE)
                // max(image_tokens, 1),
                "seconds": round(read.usage.total_seconds, 1),
                "tag_text": read.text.replace("\n", " ")[:80],
            }
        )

    table = pd.DataFrame(rows)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT_DIR / f"{photo.stem}.csv", index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()

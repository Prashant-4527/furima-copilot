"""Experiment: does schema-constrained decoding beat prompt-only JSON on our own photos?"""

import sys
from datetime import date
from pathlib import Path

import pandas as pd

from msla.llm.client import OllamaClient
from msla.vision import extract_facts

MODEL = "qwen3-vl:4b-instruct"
PHOTO_DIR = Path("data/photos_dev")
OUT_DIR = Path("runs/extractions") / date.today().isoformat()
PHOTO_SUFFIXES = {".jpg", ".jpeg", ".png"}


def main() -> None:
    photos = sorted(
        p for p in PHOTO_DIR.glob("*") if p.suffix.lower() in PHOTO_SUFFIXES
    )
    if not photos:
        sys.exit(f"No photos found. Put about 10 in {PHOTO_DIR}")

    client = OllamaClient(MODEL)
    client.generate("warm up", max_tokens=1)  # load the model so timings measure speed
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for photo in photos:
        for mode, constrained in (("schema", True), ("prompt", False)):
            out = extract_facts(client, [str(photo)], constrained=constrained)
            base = f"{photo.stem}.{mode}"
            (OUT_DIR / f"{base}.raw.txt").write_text(out.result.text, encoding="utf-8")
            if out.facts is not None:
                (OUT_DIR / f"{base}.json").write_text(
                    out.facts.model_dump_json(indent=2), encoding="utf-8"
                )
            row = {
                "photo": photo.name,
                "mode": mode,
                "ok": out.ok,
                "finish": out.result.finish_reason,
                "seconds": round(out.result.usage.total_seconds, 1),
                "prompt_tokens": out.result.usage.prompt_tokens,
                "completion_tokens": out.result.usage.completion_tokens,
                "error": out.error or "",
            }
            rows.append(row)
            line = f"{photo.name:<22} {mode:<7} ok={out.ok!s:<5} {row['seconds']:>6}s  {row['error']}"
            print(line[:160])

    table = pd.DataFrame(rows)
    table.to_csv(OUT_DIR / "summary.csv", index=False)
    print()
    print(
        table.groupby("mode")
        .agg(
            parsed=("ok", "sum"),
            runs=("ok", "size"),
            seconds=("seconds", "mean"),
            prompt_tokens=("prompt_tokens", "mean"),
            tokens=("completion_tokens", "mean"),
        )
        .round(1)
    )


if __name__ == "__main__":
    main()

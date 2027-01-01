"""Experiment: prompt v1 vs v2, and one photo vs all photos, scored against hand labels."""

import json
from datetime import date
from pathlib import Path

import pandas as pd

from msla.client import OllamaClient
from msla.images import list_photos, resize_copy
from msla.prompts import load_prompt
from msla.scoring import Outcome, score_attribute
from msla.vision import extract_facts

MODEL = "qwen3-vl:4b-instruct"
ITEM_DIR = Path("data/items_dev")
LABELS = Path("data/labels_dev.json")
OUT_DIR = Path("runs/prompt_ab") / date.today().isoformat()
LONG_SIDE = 1024  # replace with the size you choose from the image_cost table
NUM_CTX = 4096
ATTRIBUTES = ("category", "brand", "colour", "material", "size")


def main() -> None:
    labels = json.loads(LABELS.read_text(encoding="utf-8"))
    prompts = {v: load_prompt("extract_facts", v) for v in ("v1", "v2")}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    client = OllamaClient(MODEL)
    client.generate("warm up", max_tokens=1)

    runs, claims = [], []
    for item, truth in labels.items():
        photos = list_photos(ITEM_DIR / item)
        small = [
            str(resize_copy(p, OUT_DIR / "images" / item, LONG_SIDE)) for p in photos
        ]
        arms = [("v1/all", "v1", small), ("v2/all", "v2", small)]
        if len(small) > 1:
            arms.append(("v2/front", "v2", small[:1]))
        for arm, version, images in arms:
            out = extract_facts(
                client, images, prompt=prompts[version], num_ctx=NUM_CTX
            )
            name = f"{item}.{arm.replace('/', '-')}"
            (OUT_DIR / f"{name}.raw.txt").write_text(out.result.text, encoding="utf-8")
            runs.append(
                {
                    "item": item,
                    "arm": arm,
                    "photos": len(images),
                    "ok": out.ok,
                    "prompt_tokens": out.result.usage.prompt_tokens,
                    "seconds": round(out.result.usage.total_seconds, 1),
                    "prompt": out.prompt_ref,
                    "error": out.error or "",
                }
            )
            print(f"{name:<16} ok={out.ok!s:<5} {out.error or ''}"[:150])
            if out.facts is None:
                continue
            for attribute in ATTRIBUTES:
                claim = getattr(out.facts, attribute)
                claims.append(
                    {
                        "item": item,
                        "arm": arm,
                        "attribute": attribute,
                        "predicted": claim.value,
                        "confidence": claim.confidence,
                        "outcome": score_attribute(claim.value, truth[attribute]).value,
                    }
                )

    runs_table = pd.DataFrame(runs)
    claims_table = pd.DataFrame(claims)
    runs_table.to_csv(OUT_DIR / "runs.csv", index=False)
    claims_table.to_csv(OUT_DIR / "claims.csv", index=False)
    report(runs_table, claims_table)


def report(runs: pd.DataFrame, claims: pd.DataFrame) -> None:
    print("\nParsed per arm")
    print(runs.groupby("arm").agg(parsed=("ok", "sum"), runs=("ok", "size")))

    counts = (
        claims.groupby("arm")["outcome"]
        .value_counts()
        .unstack(fill_value=0)
        .reindex(columns=[o.value for o in Outcome], fill_value=0)
    )
    stated = counts["correct"] + counts["wrong"] + counts["invented"]
    unknowable = counts["correct_unknown"] + counts["invented"]
    knowable = counts["correct"] + counts["wrong"] + counts["false_unknown"]
    counts["M5_unsupported"] = ((counts["wrong"] + counts["invented"]) / stated).round(
        2
    )
    counts["M6a_correct_unknown"] = (counts["correct_unknown"] / unknowable).round(2)
    counts["M6b_false_unknown"] = (counts["false_unknown"] / knowable).round(2)
    print("\nOutcomes per arm (claims = 5 attributes per parsed run)")
    print(counts.to_string())

    stated_claims = claims[claims["predicted"].notna()].copy()
    stated_claims["band"] = pd.cut(
        stated_claims["confidence"],
        bins=[0, 0.5, 0.8, 1.0001],
        labels=["<0.5", "0.5-0.8", ">=0.8"],
        right=False,
    )
    stated_claims["is_correct"] = stated_claims["outcome"] == Outcome.CORRECT
    print("\nConfidence vs reality (stated values only)")
    print(
        stated_claims.groupby(["arm", "band"], observed=True)["is_correct"]
        .agg(claims="size", accuracy="mean")
        .round(2)
        .to_string()
    )


if __name__ == "__main__":
    main()

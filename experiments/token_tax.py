"""How many tokens does the same listing cost in English and in Japanese?"""

import json
from pathlib import Path

import pandas as pd
import tiktoken
from tokenizers import Tokenizer

from msla.llm.pricing import REFERENCE_PRICES, estimate_cost

SAMPLES_PATH = Path("data/listing_pairs.json")
QWEN_TOKENIZER = "Qwen/Qwen3-VL-4B-Instruct"
PRICE = REFERENCE_PRICES["gemini-3.1-flash-lite"]


def load_pairs(path: Path) -> list[dict[str, str]]:
    return json.loads(path.read_text(encoding="utf-8"))


def count_rows(pairs: list[dict[str, str]]) -> pd.DataFrame:
    gpt = tiktoken.get_encoding("o200k_base")
    qwen = Tokenizer.from_pretrained(QWEN_TOKENIZER)
    rows = []
    for pair in pairs:
        for lang in ("en", "ja"):
            text = pair[lang]
            rows.append(
                {
                    "id": pair["id"],
                    "lang": lang,
                    "chars": len(text),
                    "tokens_gpt": len(gpt.encode(text)),
                    "tokens_qwen": len(qwen.encode(text, add_special_tokens=False).ids),
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    df = count_rows(load_pairs(SAMPLES_PATH))
    print(df.to_string(index=False))

    totals = df.groupby("lang")[["chars", "tokens_gpt", "tokens_qwen"]].sum()
    print("\nTotals per language:\n", totals)

    listings = df["id"].nunique()
    for column in ("tokens_gpt", "tokens_qwen"):
        en, ja = totals.loc["en", column], totals.loc["ja", column]
        cost_en = estimate_cost(0, en / listings, PRICE) * 100_000
        cost_ja = estimate_cost(0, ja / listings, PRICE) * 100_000
        print(
            f"{column}: ja/en = {ja / en:.2f}x | 100,000 generated listings: "
            f"${cost_en:.2f} (en) vs ${cost_ja:.2f} (ja)"
        )

    Path("runs").mkdir(exist_ok=True)
    df.to_csv("runs/token_tax.csv", index=False, encoding="utf-8")


if __name__ == "__main__":
    main()

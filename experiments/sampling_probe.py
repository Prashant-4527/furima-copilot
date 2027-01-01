"""What do temperature and max_tokens actually change?"""

from statistics import mean

from msla.llm.client import OllamaClient

MODEL = "qwen3-vl:4b-instruct"
PROMPT = (
    "Write a two-sentence Mercari listing description for a used black leather wallet."
)


def main() -> None:
    client = OllamaClient(MODEL)
    client.generate(
        "Hello", max_tokens=1
    )  # warm-up: load the model so timings are fair

    for temperature in (0.0, 0.7, 1.2):
        runs = [
            client.generate(PROMPT, temperature=temperature, max_tokens=80)
            for _ in range(3)
        ]
        distinct = len({run.text for run in runs})
        speed = mean(run.usage.tokens_per_second for run in runs)
        print(
            f"temperature={temperature}: {distinct} distinct of 3 | {speed:.1f} tokens/s"
        )

    for limit in (10, 40, 160):
        run = client.generate(PROMPT, max_tokens=limit)
        print(
            f"max_tokens={limit}: generated {run.usage.completion_tokens} | "
            f"finish_reason={run.finish_reason} | ends with {run.text[-30:]!r}"
        )

    first = client.generate(PROMPT, max_tokens=1)
    second = client.generate(PROMPT, max_tokens=1)
    print(
        "prompt tokens, same prompt twice:",
        first.usage.prompt_tokens,
        second.usage.prompt_tokens,
    )


if __name__ == "__main__":
    main()

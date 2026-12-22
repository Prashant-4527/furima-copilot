# ADR-0002: Local-first models served by Ollama

**Status:** Accepted (the specific model is chosen later by benchmark)  
**Date:** 2026-10-26

## Context

- No paid API subscription is available.
- Item photos are private seller data and should not leave the machine by default.
- Target hardware: Windows 11 laptop, NVIDIA RTX 3060 with 6 GB VRAM, 32 GB RAM.
- Learning goals include how models fit in memory, quantization, and constrained decoding, which hosted APIs hide.
- Mercari's 2024 engineering post describes fine-tuning a small model (gemma-2b-it) and serving it as a 4-bit GGUF, so a small-model direction is realistic.
- Ollama's library pages (read 2026-10-26) list Qwen3-VL in 2B (1.9 GB), 4B (3.3 GB) and 8B (6.2 GB) sizes, and Gemma 4 in E2B, E4B and 12B sizes, all accepting images. Qwen3-VL needs Ollama 0.12.7 or newer. Ollama's structured outputs accept a JSON schema, including with images.
- Google's Gemini API pricing page (read 2026-10-26) says free-tier inputs are used to improve Google's products.

## Decision

- Ollama is the default runtime, behind a thin provider interface so other backends are adapters.
- Candidates to benchmark on the gold set: Qwen3-VL 4B and 8B, Gemma 4 E2B and E4B (the 8B-class models partly run on CPU/RAM). A text-only model for drafting is chosen the same way.
- Provisional first model: `qwen3-vl:4b`, temperature 0. The final choice is recorded in a later ADR with the numbers.
- The Gemini free tier is optional, as a fallback or reference, for non-sensitive items only. Gold-set photos stay local.
- No paid-API adapter is built unless access exists.

## Alternatives considered

- **Paid API only:** stronger models, but no access, and photos would leave the machine.
- **Local only, no provider interface:** simpler now, but locks the code to one runtime and blocks fair comparisons.
- **Hybrid with a cloud default:** conflicts with the privacy goal and the no-subscription constraint.

## Consequences

- **Good:** zero cost, private, repeatable, and teaches memory and quantization trade-offs.
- **Bad or risky:** weaker and slower models than frontier APIs; 6 GB VRAM limits size and speed; results cannot be extrapolated to other models, so every report names the model version, quantization, Ollama version and hardware.

## Revisit when

Another model wins the benchmark, Ollama or model licences change, or paid access becomes available.

## References

- https://ollama.com/library/qwen3-vl (read 2026-10-26)
- https://ollama.com/library/gemma4 (read 2026-10-26)
- https://docs.ollama.com/capabilities/structured-outputs (read 2026-10-26)
- https://ai.google.dev/gemini-api/docs/pricing (read 2026-10-26)
- https://engineering.mercari.com/en/blog/entry/20240913-fine-tuning-an-llm-to-extract-dynamically-specified-attributes/

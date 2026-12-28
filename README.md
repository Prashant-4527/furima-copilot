# Furima Copilot

**A local-first AI assistant for turning second-hand item photos and seller-confirmed details into editable Japanese marketplace listings.**

Furima Copilot is an independent AI engineering portfolio project. It explores a practical question: how can a vision-language model help describe a second-hand item without quietly inventing its brand, size, material, or condition?

The design emphasizes evidence-backed extraction, explicit uncertainty, typed validation, local inference, and seller review.

> **Project status: Early development — extraction foundation implemented; end-to-end listing workflow and systematic evaluation are still in progress.**

This project is independent and is **not affiliated with, endorsed by, or an official integration for Mercari**.

## The problem

A photo can reveal useful item attributes, but it cannot reliably establish every detail a buyer needs. A model may produce plausible descriptions that are not supported by the image. Valid JSON alone does not solve this: structurally correct output can still contain incorrect facts.

Furima Copilot separates model generation from application-level validation and aims to make unsupported or uncertain claims visible.

## Current implementation

The repository currently contains the first extraction foundation:

- **LLM client abstraction:** an `LLMClient` Protocol separates application logic from the inference provider.
- **Ollama integration:** `OllamaClient` sends text prompts and optional images to Ollama and captures generated text, completion information, token counts, and timing data.
- **Typed item-facts schema:** Pydantic models define attributes such as category, brand, colour, material, size, condition, and visible defects.
- **Evidence and uncertainty rules:** an unavailable attribute uses `null` with confidence `0`; a populated attribute must include evidence. Unknown-word placeholders and extra fields are rejected.
- **Two generation modes:** the extraction function can pass a JSON Schema to Ollama or use prompt-specified JSON without the schema constraint.
- **Validation and failure reporting:** model output is parsed with Pydantic. Invalid or truncated responses return an `Extraction` result with an error instead of being treated as successful facts.
- **Automated tests:** fake clients test the application and provider-adapter behavior without requiring live model inference for every test.

### Current extraction flow

```text
Item photo + extraction prompt
              |
              v
       extract_facts()
              |
              v
         LLMClient
              |
       +------+------+
       |             |
 JSON Schema      Prompt-only
 constrained       JSON mode
       |             |
       +------+------+
              |
              v
        OllamaClient
              |
              v
       Model response
              |
              v
   Truncation + Pydantic
        validation
              |
       +------+------+
       |             |
   Valid facts    Failure reason
```

The same Pydantic validation step is applied after either generation mode. This is intentional: generation constraints can improve format adherence, but the application must still validate the response it receives.

## Structured generation: what has and has not been established

A prototype experiment was added using **Qwen3-VL 4B Instruct**, comparing JSON Schema-constrained generation with prompt-specified JSON generation.

The code paths and application behavior have also been tested with fake clients. Those automated tests verify that the schema is passed only in constrained mode, that output is parsed and validated, and that failures such as malformed or truncated responses are reported.

**This is not yet a systematic model benchmark.** The project has not established comparative performance across a fixed, reviewed image set. Parsing success rates, factual accuracy, latency, and token usage still need to be measured consistently before drawing conclusions about which mode is more reliable.

A key distinction: schema validity is not factual correctness. A model can return a perfectly valid object while making an unsupported claim about the item.

## Technology

| Area | Current choice |
| --- | --- |
| Language | Python 3.12+ |
| Dependency and project management | uv |
| Local inference integration | Ollama |
| Model experiment | Qwen3-VL 4B Instruct |
| Data contracts and validation | Pydantic |
| Automated tests | pytest |
| Linting and formatting | Ruff |
| Tokenization experiment | tiktoken and Hugging Face tokenizers |

Model choice remains an experimental decision. Quality, Japanese performance, latency, memory use, and hardware requirements need to be evaluated before selecting a production configuration.

## Development roadmap

### Implemented

- [x] Define the problem, initial requirements, and project scope.
- [x] Create the Python package scaffold and dependency configuration.
- [x] Define typed item-facts models with evidence and uncertainty validation.
- [x] Introduce an LLM client Protocol and an Ollama adapter.
- [x] Implement image-based fact extraction with constrained and prompt-only JSON modes.
- [x] Validate model responses and report malformed or truncated output.
- [x] Add automated tests using fake clients.
- [x] Record the initial structured-output experiment and its limitations.

### Next

- [ ] Run a controlled comparison on a fixed, manually reviewed set of item photos.
- [ ] Measure parse/schema pass rate, field-level factual accuracy, unsupported claims, latency, and token usage.
- [ ] Review confidence behavior; do not interpret model-reported confidence as a calibrated probability.
- [ ] Improve extraction prompts and document representative failure cases.
- [ ] Build the seller-confirmed facts and missing-information workflow.
- [ ] Implement Japanese listing generation from validated and seller-confirmed facts.
- [ ] Add deterministic listing checks and a human review/editing interface.
- [ ] Document reproducible results, hardware, model settings, and limitations.

## Evaluation approach

The planned evaluation set will contain manually reviewed item photos with expected attributes. Both generation modes should receive the same inputs and settings wherever possible.

| Metric | What it measures |
| --- | --- |
| Parse / schema pass rate | Share of raw model responses accepted by the parser and Pydantic schema |
| Field-level accuracy | Whether extracted attributes match the reviewed reference facts |
| Evidence support | Whether each populated attribute is actually supported by the image |
| Unsupported-claim rate | Frequency of attributes asserted without sufficient visual evidence |
| Unknown handling | Whether attributes that cannot be established are left unavailable |
| Latency and token usage | Inference cost and response time under recorded settings |
| Japanese listing quality | Human review of naturalness, clarity, and factual fidelity once drafting is implemented |

The dataset, prompts, model version, and inference settings should be held constant during comparisons. Results should be reported by metric rather than collapsed into a single score. **No benchmark results are claimed at this stage.**

## Getting started

### Prerequisites

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/) for live local inference

### Set up the project

```bash
git clone https://github.com/Prashant-4527/furima-copilot.git
cd furima-copilot
uv sync --group dev
```

Run the automated test suite:

```bash
uv run pytest
```

Run Ruff checks:

```bash
uv run ruff check .
uv run ruff format --check .
```

The current command-line entry point is a scaffold placeholder; it does **not** provide a complete listing-generation workflow yet. Live extraction also requires a running Ollama service and a locally available compatible model. The exact model and runtime settings should be recorded when running experiments.

## Scope and limitations

The current project does not:

- Scrape Mercari or collect marketplace listings for price prediction.
- Publish listings, access seller accounts, or integrate with Mercari.
- Guarantee authenticity, safety, or the absence of defects from photos.
- Treat model-generated confidence as a calibrated probability.
- Claim that valid structured output guarantees correct extracted facts.
- Claim benchmarked superiority of schema-constrained generation over prompt-only JSON.
- Guarantee perfect Japanese, marketplace compliance, or improved sales.

Marketplace requirements and listing constraints must be checked against current official guidance before release.

## Engineering decisions

Important design choices and their rationale are documented in [Architecture Decision Records](docs/adr/) and the [development log](docs/devlog.md). The structured-output notes explain the distinction between generation constraints and application-level validation.

## Why this project?

Furima Copilot is a hands-on exploration of practical AI engineering: model integration, typed interfaces, structured generation, deterministic validation, testing, evaluation design, and responsible handling of uncertain model outputs.

The goal is to build a system whose behavior can be inspected, tested, and explained—not simply one that produces convincing text.

## Disclaimer

Furima Copilot is an independent learning and portfolio project. Mercari is a third-party marketplace; this repository is not an official Mercari product, partnership, or integration.

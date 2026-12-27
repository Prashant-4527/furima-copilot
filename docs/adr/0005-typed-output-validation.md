# ADR-0004: LLM Client Interface

**Status:** Accepted  
**Date:** 2026-12-27

## Context

Furima Copilot needs to communicate with a language model for tasks such as extracting item attributes from photos and generating listing drafts.

The application should not need to know the implementation details of a specific model provider.

Directly calling the Ollama SDK from application modules would couple the application logic to Ollama. It would also make testing more difficult because tests would depend on external model inference or require extensive mocking.

The project also needs a consistent way to pass prompts, images, generation parameters and optional JSON Schema constraints to a model.

## Decision

Define an `LLMClient` Protocol that specifies the interface expected from an LLM provider.

The interface exposes a `generate()` method that accepts:

- A text prompt.
- Optional image paths.
- Temperature.
- An optional maximum output-token limit.
- An optional JSON Schema for structured generation.

The method returns an `LLMResult` containing generated text, model information, completion status and usage statistics.

`OllamaClient` implements this interface using the Ollama Python client.

Application modules such as `vision.py` depend on the `LLMClient` interface instead of directly depending on `OllamaClient`.

Tests can inject a fake implementation to test application behavior without running an actual model.

## Alternatives considered

- **Direct Ollama calls from application modules:** Simple initially, but couples application logic to the provider and makes isolated testing harder.

- **Using only a concrete OllamaClient:** Works for the current provider, but does not explicitly define the behavior expected from alternative implementations.

- **Building a complete multi-provider framework:** Provides more flexibility, but introduces unnecessary complexity while Ollama is the only implemented provider.

## Consequences

**Positive:**
- Application logic is separated from provider-specific implementation details.
- Tests can use deterministic fake clients without requiring model inference.
- A future provider can implement the same interface.
- The interface provides a consistent contract for model inputs and outputs.

**Negative or limitations:**
- The interface must evolve when new model capabilities are required.
- Different providers may support different generation features.
- The interface does not automatically make different models equivalent in output quality or behavior.
- The current implementation still has the protocol and Ollama implementation in the same module.

## Revisit when

Another inference provider is introduced, the current interface cannot express a required model capability, or provider-specific behavior starts leaking into application modules.

## References

- `src/msla/llm/client.py`
- `src/msla/llm/results.py`
- `src/msla/vision.py`
- `tests/test_client.py`
- `tests/test_vision.py`
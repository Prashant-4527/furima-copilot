# ADR-0001: Workflow first; agentic behaviour only at decision points

**Status:** Accepted  
**Date:** 2026-10-26

## Context

The product turns a photo into a reviewed listing draft. The steps are known in advance: extract facts, check them, draft the text, verify it, let the seller review.

Anthropic's article on building effective agents defines the two designs: "Workflows are systems where LLMs and tools are orchestrated through predefined code paths", while "agents ... are systems where LLMs dynamically direct their own processes and tool usage". It recommends "finding the simplest solution possible, and only increasing complexity when needed", and notes that workflows give "predictability and consistency for well-defined tasks".

Mercari's 2023 engineering post on LLMs in production lists the same lessons from experience: start with simple prompt engineering, and expect inconsistent output and hard-to-detect hallucinations that need pre- and post-processing.

Every extra degree of autonomy multiplies the paths to test. Small local models (ADR-0002) are also less reliable at free-form tool calling.

## Decision

Build a fixed pipeline: photo, then facts, then (later) retrieval, then draft, then verify, then seller review. LLM calls happen inside steps; plain code decides the order.

Autonomy is allowed only where fixed code cannot decide:

1. The verify-and-repair loop (maximum 2 attempts, then ask the seller).
2. Choosing which missing facts to ask the seller about.

Model output never triggers a side effect without a validator. Nothing is published automatically.

## Alternatives considered

- **One big prompt from photo to listing:** simplest, but there are no checkpoints to validate, debug or measure.
- **Fully autonomous agent with tools:** flexible, but non-deterministic, costly to evaluate and fragile with small local models.

## Consequences

- **Good:** each step can be tested and measured on its own; latency is predictable; failures are easy to locate.
- **Bad or risky:** less flexible for unusual items; more code than a single prompt; the agent story is deliberately small.

## Revisit when

Evaluation shows the fixed routing loses accuracy on rare item types, and an agentic step beats it on the same frozen test set within the latency budget.

## References

- Anthropic, "Building effective agents" (read 2026-10-26): https://www.anthropic.com/engineering/building-effective-agents
- Mercari Engineering, "Leveraging LLMs in production" (2023): https://engineering.mercari.com/en/blog/entry/20231219-leveraging-llms-in-production-looking-back-going-forward/

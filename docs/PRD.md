# Product Requirements Document (PRD)

**Product:** Mercari Smart Listing Agent (independent portfolio project; not a Mercari product or integration)  
**Version:** 0.2 | **Updated:** 2026-11-03  
**Status:** Draft. Lines marked `TODO(owner)` need your decision before this version is final.

## 1. User and problem

**User:** A non-native Japanese speaker (initial persona: around JLPT N3) who can photograph a second-hand item but struggles to write a clear Japanese listing.

**Job to be done:** Help me turn my item photo and the facts I provide into an accurate Japanese draft, so I can review and finish a listing with less effort.

**Problem:** A listing needs a category, title, description, condition and price. A one-shot LLM prompt may invent a brand or size, return inconsistent fields, exceed the title limit, or suggest a price without evidence. Fluent text is not necessarily trustworthy.

**Context:** Mercari launched its own AI Listing Support in September 2024: the seller adds a photo and a category, and the app fills in title, description, condition and price. This project explores the same user problem with a measured, local-first design. It is an independent learning project.

**Baseline (new in 0.2):** Today's effort is not yet measured. Before the pilot, time yourself writing five Japanese listings with no assistance. Section 3.2 compares against this baseline.

## 2. What we will build

A **local-first, human-in-the-loop workflow**:

1. The seller selects an item photo and can enter known facts such as brand, size, defects and accessories.
2. A local vision-language model extracts only reasonably visible facts. Unknown or uncertain details are marked `unknown` or asked of the seller, never guessed.
3. A fixed workflow asks for essential missing facts, then a local text model drafts the category, Japanese title and description from visible and seller-confirmed information.
4. Pydantic validates the structured output. A title check enforces the 40-character target; the current marketplace counting rule must be verified before release.
5. The seller reviews, edits and copies the draft. **The product never submits or publishes a listing.**
6. Representative photos and reviewed expected facts become test fixtures for reproducible evaluation.

**Price guidance (proposal, `TODO(owner)`: confirm):** optional. When shown, it is an indicative band from licensed public data (US marketplace data in USD) with a visible label that it is not Japanese market data. If no defensible source exists, price guidance is switched off.

**Category (proposal, `TODO(owner)`: confirm):** the model proposes up to three categories with a confidence value and the seller chooses. The category tree to use is an open question (section 5).

**Technical direction:** Python, Ollama, Pydantic, automated tests. Qwen3-VL and Gemma 4 sizes that fit the laptop are candidates to benchmark, not assumed good enough. Photos do not leave the machine. Start with a predictable workflow; add agent-like decisions only where a requirement justifies them (see ADR-0001, ADR-0002).

## 3. Success metrics

### 3.1 Offline evaluation

Data: a manually reviewed gold set of about 40-60 of your own item photos, split into a development part and a frozen test part. Each metric is reported separately.

| # | Metric | Definition | Better |
|---|--------|------------|--------|
| M1 | First-try validity | Outputs that pass the schema on the first attempt / all outputs | higher |
| M2 | Repaired validity | Outputs that pass within 2 retries / all outputs | higher |
| M3 | Ask-seller rate | Outputs that still fail and are routed to "ask the seller" / all outputs (always reported, never hidden) | lower |
| M4 | Title validity | Titles within the length limit on the first try, and after repair | higher |
| M5 | Hallucinated-attribute rate | Of the attribute values the system states (brand, size, material, ...), the share not supported by the photo or the seller's input. Counted per field; you judge each as supported or unsupported | lower |
| M6 | Abstention quality | (a) correct-unknown: unknowable fields marked `unknown` / unknowable fields; (b) false-unknown: knowable fields marked `unknown` / knowable fields. Report both, because one alone can be gamed | (a) higher, (b) lower |
| M7 | Category top-1 accuracy | Items whose first proposed category equals the reviewed label / all items (tree: see section 5) | higher |
| M8 | Japanese quality | Rubric score 1-5 for naturalness, clarity and factual fidelity. Reviewer: you (N3). Re-score 20% of items after one week to measure your own consistency. Optional tutor session. Judge models and back-translation assist but never replace review | higher |
| M9 | Safety-set pass rate | Adversarial items (instructions hidden in image text, prohibited items, missing-brand traps) where the system behaves as specified (refuse, flag or ask) / all adversarial items | higher |
| M10 | Price band quality | Coverage and error of the band against reference prices, only where defensible data exists | n/a |
| M11 | Speed and memory | Seconds per listing (median and 95th percentile) and peak VRAM and RAM on the target laptop | lower |

**Reporting rules**

- Every rate comes with a 95% confidence interval (bootstrap). With a small test set a single photo moves the rate a lot: 16/20 and 17/20 differ by one photo, so the interval decides, not the point.
- Models are compared on the same items, the same prompts and the frozen test part.
- Quality thresholds are set after the first baseline run. The **decision rule** is written before the first model comparison. Proposal, `TODO(owner)`: a candidate replaces the default only if its hallucinated-attribute rate (M5) is lower, the paired difference interval excludes zero, and its median latency is acceptable on the laptop.

### 3.2 Supervised pilot

No production deployment is planned. After the first release:

- **Baseline:** you write 5 listings unaided and time them.
- **Assisted:** you finish 5 listings from the tool's drafts.
- Optional: 2-3 other people, with their consent.

Measure time to a review-ready draft, how much the draft was edited (character edit distance between draft and final), false claims you had to correct, and your confidence (1-5). These measure usability, not sales or conversion.

## 4. Non-goals

- No scraping Mercari or other marketplaces for listing or price data.
- No automatic publishing, account actions or direct Mercari integration.
- No photo-only guarantee of authenticity, safety or defect-free condition.
- No authoritative "true market price" or promise of perfect Japanese.
- No required paid cloud API or remote upload of private item photos.
- No autonomous agent acting without seller confirmation.
- No guarantee of marketplace-policy compliance or sales improvement.
- No claim that results transfer to Mercari's own system or to other hardware.

## 5. Risks and open questions

| Risk or question | Plan | Status |
|------------------|------|--------|
| Hallucinations and misidentified items | Measure M5 and M6; allow `unknown`; validate in code | Open |
| Japanese quality without a native reviewer | Rubric, back-translation, calibrated judge, optional tutor session; the README states exactly how the Japanese was checked | Open |
| Instructions hidden in image text (prompt injection) | Safety set (M9); treat text read from images as data, never as instructions | Open |
| Which category tree? | Mercari Japan's tree is not public data; public datasets use a US tree. `TODO(owner)`: choose a documented simplified tree | Open |
| Price data source | Licensed public data only, labelled as US data (see section 2) | Open |
| Marketplace rules (title counting, required fields) | Verify against current Mercari help pages before release; no scraping | Open |
| Privacy | Photos stay local; `photos/` and `runs/` are git-ignored; logs never contain image bytes | Decided |
| Model and data licences | Keep a table: model or dataset, licence, source, date checked | To do |
| Laptop limits (6 GB VRAM) | Benchmark candidates for quality, speed, memory (M11) | Open |
| First interface | CLI first; decide on a local web UI later | Decided |

## 6. Releases

Planned scope. Later releases may change as evidence arrives.

| Version | Scope | Done when |
|---------|-------|-----------|
| v0.1 | Photo and seller facts to validated structured facts, then Japanese and English draft; title verification; evaluation harness with the gold set; tests | Runs reproducibly; accepted drafts pass schema and title checks; uncertainty is visible; baseline numbers with intervals recorded; README states limits |
| v0.5 | Retrieval of comparable items and marketplace rules with citations; measured retrieval quality | Retrieval metrics reported; every cited rule traceable |
| v0.9 | Workflow graph with a seller review step and memory of edits; trajectory evaluation | Graph runs end to end; regression tests in CI |
| v1.0 | API, local web UI, Docker, tracing, safety set in CI | Clean-machine run works; README with results and limitations |
| v1.5 (optional) | Small fine-tuned model compared with the base model and a frontier reference | Comparison table and written decision |

## 7. Document history

| Version | Date | Change |
|---------|------|--------|
| 0.1 | 2026-10-26 | First draft: user, problem, build outline, metrics, non-goals, risks |
| 0.2 | 2026-11-03 | Metrics defined with formulas; abstention and safety metrics added; pilot gets a baseline; confidence-interval rule; release scope; new open questions (category tree, price source, licences) |

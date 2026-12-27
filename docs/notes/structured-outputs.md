# Structured Outputs and Validation

## 1. What is a structured output?

A structured output is model-generated data that follows a predefined format rather than returning unrestricted text.

For Furima Copilot, structured outputs allow the vision model to return item attributes in a predictable JSON format.

Example:

```json
{
  "brand": {
    "value": null,
    "confidence": 0.0,
    "evidence": null
  }
}
```

This representation makes missing information explicit.

## 2. Prompt instructions versus JSON Schema

A prompt can instruct an LLM to return JSON.

However, instructions alone do not guarantee that the response follows the requested structure.

JSON Schema describes the expected structure, including properties, data types and constraints.

Furima uses Pydantic to generate a JSON Schema from its application models.

## 3. How Furima uses JSON Schema

The application generates a schema using:

```python
schema = ItemFacts.model_json_schema()
```

The schema is passed to the LLM client:

```python
result = client.generate(
    prompt,
    images=images,
    temperature=0.0,
    max_tokens=max_tokens,
    json_schema=schema if constrained else None,
)
```

The Ollama client forwards the schema through its `format` parameter.

## 4. Why Pydantic is still required

Structured generation helps the model follow the expected output format, but application-level validation is still necessary.

Furima validates responses using:

```python
facts = ItemFacts.model_validate_json(result.text)
```

The application can therefore reject invalid values, missing evidence and violations of custom validation rules.

## 5. Why we use null instead of unknown

JSON `null` represents an unavailable value.

In Python, the equivalent is `None`.

For Furima:

- A known brand is represented as a string.
- An unavailable brand is represented as `null`.
- An unavailable attribute must have confidence zero.
- A known attribute must include evidence.

A string such as `"unknown"` is rejected because it is a text value, not an absent value.

## 6. What happens when validation fails?

The extraction pipeline returns an `Extraction` object.

It contains:

- `facts`: validated ItemFacts, or None.
- `result`: the original LLMResult.
- `error`: a description of the validation failure, if applicable.

Truncated responses are also reported as failures before parsing.

The current extraction function reports failure; retry orchestration is a separate workflow responsibility.

## 7. Limitations

A valid JSON response does not guarantee that the extracted facts are correct.

For example, a model can produce a valid brand value without actually seeing that brand in the photo.

Similarly, a model-generated confidence score is not necessarily a calibrated probability.

Factual correctness therefore needs separate evaluation using reviewed photos and expected facts.

## 8. What I would explain to an interviewer

Furima uses Pydantic to define a typed contract for vision-model outputs. I generate JSON Schema from those models and pass it to Ollama for constrained generation.

After generation, I still validate the raw response using Pydantic because structured generation alone does not enforce all application-specific rules or guarantee factual accuracy.

This separation makes the extraction pipeline more predictable, testable and easier to debug.